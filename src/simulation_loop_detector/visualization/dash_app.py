import json
import math
from typing import Any, Dict, Iterable, List, Sequence, Tuple

import dash
import dash_cytoscape as cyto
import networkx as nx
from dash import Dash, Input, Output, State, dcc, html, no_update

from simulation_loop_detector.core.analyzer import AnalysisSnapshot, analyze_graph
from simulation_loop_detector.io_parser import (
    parse_edges_text,
    parse_vertices_text,
    stringify_edge_list,
    stringify_node_list,
)
from simulation_loop_detector.types import Edge, NodeId

SAMPLE_EDGES_TEXT = "\n".join(
    [
        "A,B",
        "B,C",
        "C,A",
        "C,D",
        "D,E",
        "E,F",
        "F,D",
        "G,G",
        "H,I",
    ]
)
SAMPLE_VERTICES_TEXT = "A B C D E F G H I"


def _serialize_node(node_id: NodeId) -> Dict[str, Any]:
    return {"type": type(node_id).__name__, "value": node_id}


def _deserialize_node(node_data: Dict[str, Any]) -> NodeId:
    node_type = node_data.get("type")
    node_value = node_data.get("value")
    if node_type == "int":
        return int(node_value)
    if node_type == "float":
        return float(node_value)
    return node_value


def _node_to_id(node_id: NodeId) -> str:
    return json.dumps(_serialize_node(node_id), ensure_ascii=False, sort_keys=True)


def _id_to_node(encoded_node_id: str) -> NodeId:
    return _deserialize_node(json.loads(encoded_node_id))


def _edge_to_key(edge: Edge) -> str:
    source_node, target_node = edge
    return json.dumps([_node_to_id(source_node), _node_to_id(target_node)], ensure_ascii=False)


def _key_to_edge(edge_key: str) -> Edge:
    source_node_id, target_node_id = json.loads(edge_key)
    return (_id_to_node(source_node_id), _id_to_node(target_node_id))


def _serialize_graph(vertices: Iterable[NodeId], edges: Iterable[Edge]) -> Dict[str, Any]:
    sorted_vertices = sorted(set(vertices), key=repr)
    sorted_edges = sorted(set(edges), key=lambda edge: (repr(edge[0]), repr(edge[1])))
    return {
        "vertices": [_serialize_node(node_id) for node_id in sorted_vertices],
        "edges": [
            {"source": _serialize_node(source_node), "target": _serialize_node(target_node)}
            for source_node, target_node in sorted_edges
        ],
    }


def _deserialize_graph(graph_data: Dict[str, Any]) -> Tuple[List[NodeId], List[Edge]]:
    vertices = [_deserialize_node(item) for item in graph_data.get("vertices", [])]
    edges = [
        (_deserialize_node(item["source"]), _deserialize_node(item["target"]))
        for item in graph_data.get("edges", [])
    ]
    return vertices, edges


def _format_analysis(snapshot: AnalysisSnapshot, hidden_nodes: Sequence[NodeId], hidden_edges: Sequence[Edge]) -> str:
    payload = {
        "has_loop": snapshot.has_loop,
        "detected_loops": [stringify_node_list(loop_nodes) for loop_nodes in snapshot.detected_loops],
        "loop_edges": stringify_edge_list(snapshot.loop_edges),
        "active_vertices": stringify_node_list(snapshot.active_vertices),
        "active_edges": stringify_edge_list(snapshot.active_edges),
        "hidden_nodes": stringify_node_list(hidden_nodes),
        "hidden_edges": stringify_edge_list(hidden_edges),
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _format_suggestion(snapshot: AnalysisSnapshot) -> str:
    payload = {
        "suggested_break_edge": (
            f"{repr(snapshot.suggested_break_edge[0])} -> {repr(snapshot.suggested_break_edge[1])}"
            if snapshot.suggested_break_edge is not None
            else None
        ),
        "greedy_feedback_arc_set": stringify_edge_list(snapshot.greedy_feedback_arc_set),
        "breaks_all_loops_after_greedy": snapshot.breaks_all_loops_after_greedy,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def _build_cytoscape_elements(snapshot: AnalysisSnapshot) -> List[Dict[str, Any]]:
    loop_node_set = {node_id for loop_nodes in snapshot.detected_loops for node_id in loop_nodes}
    loop_edge_set = set(snapshot.loop_edges)

    graph_model = nx.DiGraph()
    for node_id in snapshot.active_vertices:
        graph_model.add_node(_node_to_id(node_id), label=repr(node_id))
    for source_node, target_node in snapshot.active_edges:
        graph_model.add_edge(_node_to_id(source_node), _node_to_id(target_node))

    if graph_model.number_of_nodes() > 0:
        spring_constant = 1.3 / math.sqrt(max(graph_model.number_of_nodes(), 1))
        position_map = nx.spring_layout(graph_model, seed=42, k=spring_constant)
    else:
        position_map = {}

    elements: List[Dict[str, Any]] = []
    for node_id in snapshot.active_vertices:
        encoded_node_id = _node_to_id(node_id)
        position = position_map.get(encoded_node_id, (0.0, 0.0))
        node_classes = "loop-node" if node_id in loop_node_set else ""
        elements.append(
            {
                "data": {"id": encoded_node_id, "label": repr(node_id)},
                "position": {"x": float(position[0]) * 500.0, "y": float(position[1]) * 500.0},
                "classes": node_classes,
            }
        )

    for source_node, target_node in snapshot.active_edges:
        source_node_id = _node_to_id(source_node)
        target_node_id = _node_to_id(target_node)
        edge_classes = "loop-edge" if (source_node, target_node) in loop_edge_set else ""
        elements.append(
            {
                "data": {
                    "id": _edge_to_key((source_node, target_node)),
                    "source": source_node_id,
                    "target": target_node_id,
                },
                "classes": edge_classes,
            }
        )

    return elements


def create_dash_app() -> Dash:
    initial_vertices = parse_vertices_text(SAMPLE_VERTICES_TEXT)
    initial_edges = parse_edges_text(SAMPLE_EDGES_TEXT)
    initial_graph_data = _serialize_graph(initial_vertices, initial_edges)

    app = Dash(__name__)
    app.title = "Kahn + Tarjan 回环检测"
    app.layout = html.Div(
        [
            dcc.Store(id="graph-store", data=initial_graph_data),
            dcc.Store(id="hidden-store", data={"nodes": [], "edges": []}),
            dcc.Store(id="selection-store", data={"node_id": None, "edge_key": None}),
            html.H2("仿真模型回环检测与精确定位"),
            html.Div(
                [
                    html.Div(
                        [
                            html.H4("输入"),
                            dcc.Textarea(
                                id="edges-input",
                                value=SAMPLE_EDGES_TEXT,
                                style={"width": "100%", "height": "180px"},
                            ),
                            dcc.Textarea(
                                id="vertices-input",
                                value=SAMPLE_VERTICES_TEXT,
                                style={"width": "100%", "height": "80px", "marginTop": "8px"},
                            ),
                            html.Div(
                                [
                                    html.Button("构建/更新图", id="apply-graph-button", n_clicks=0),
                                    html.Button("加载示例", id="sample-button", n_clicks=0, style={"marginLeft": "8px"}),
                                ],
                                style={"marginTop": "10px"},
                            ),
                            html.H4("交互"),
                            html.Div(id="selection-output", style={"whiteSpace": "pre-wrap"}),
                            html.Div(
                                [
                                    html.Button("隐藏选中节点", id="hide-node-button", n_clicks=0),
                                    html.Button("隐藏选中边", id="hide-edge-button", n_clicks=0, style={"marginLeft": "8px"}),
                                    html.Button("重置隐藏", id="reset-hidden-button", n_clicks=0, style={"marginLeft": "8px"}),
                                ],
                                style={"marginTop": "8px"},
                            ),
                            html.Pre(id="build-output", style={"marginTop": "12px", "fontSize": "12px"}),
                        ],
                        style={"width": "28%", "padding": "10px"},
                    ),
                    html.Div(
                        [
                            cyto.Cytoscape(
                                id="topology-graph",
                                layout={"name": "preset"},
                                elements=[],
                                style={"width": "100%", "height": "720px", "border": "1px solid #c0c0c0"},
                                stylesheet=[
                                    {
                                        "selector": "node",
                                        "style": {
                                            "label": "data(label)",
                                            "background-color": "#1565c0",
                                            "color": "#111111",
                                            "text-background-color": "#ffffff",
                                            "text-background-opacity": 0.9,
                                            "text-background-padding": "2px",
                                            "font-size": "12px",
                                        },
                                    },
                                    {
                                        "selector": "edge",
                                        "style": {
                                            "curve-style": "bezier",
                                            "target-arrow-shape": "triangle",
                                            "line-color": "#6d6d6d",
                                            "target-arrow-color": "#6d6d6d",
                                            "width": 2,
                                        },
                                    },
                                    {
                                        "selector": ".loop-node",
                                        "style": {
                                            "background-color": "#d32f2f",
                                            "border-width": 2,
                                            "border-color": "#7f0000",
                                        },
                                    },
                                    {
                                        "selector": ".loop-edge",
                                        "style": {
                                            "line-color": "#d32f2f",
                                            "target-arrow-color": "#d32f2f",
                                            "width": 4,
                                        },
                                    },
                                ],
                            ),
                            html.Div(
                                [
                                    html.H4("检测结果"),
                                    html.Pre(id="analysis-output", style={"fontSize": "12px", "whiteSpace": "pre-wrap"}),
                                    html.H4("破环建议"),
                                    html.Pre(id="suggestion-output", style={"fontSize": "12px", "whiteSpace": "pre-wrap"}),
                                ],
                                style={"marginTop": "12px"},
                            ),
                        ],
                        style={"width": "72%", "padding": "10px"},
                    ),
                ],
                style={"display": "flex", "flexDirection": "row"},
            ),
        ],
        style={"fontFamily": "Arial, sans-serif"},
    )

    @app.callback(
        Output("edges-input", "value"),
        Output("vertices-input", "value"),
        Input("sample-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def load_sample_data(_: int) -> Tuple[str, str]:
        return SAMPLE_EDGES_TEXT, SAMPLE_VERTICES_TEXT

    @app.callback(
        Output("graph-store", "data"),
        Output("hidden-store", "data"),
        Output("selection-store", "data"),
        Output("build-output", "children"),
        Input("apply-graph-button", "n_clicks"),
        State("edges-input", "value"),
        State("vertices-input", "value"),
        State("graph-store", "data"),
        prevent_initial_call=True,
    )
    def apply_graph_data(
        _: int,
        edges_input_value: str,
        vertices_input_value: str,
        current_graph_data: Dict[str, Any],
    ) -> Tuple[Dict[str, Any], Dict[str, List[str]], Dict[str, str | None], str]:
        try:
            parsed_vertices = parse_vertices_text(vertices_input_value)
            parsed_edges = parse_edges_text(edges_input_value)
            updated_graph_data = _serialize_graph(parsed_vertices, parsed_edges)
            build_text = json.dumps(
                {
                    "status": "ok",
                    "vertices": len(updated_graph_data["vertices"]),
                    "edges": len(updated_graph_data["edges"]),
                },
                ensure_ascii=False,
                indent=2,
            )
            return updated_graph_data, {"nodes": [], "edges": []}, {"node_id": None, "edge_key": None}, build_text
        except ValueError as parse_error:
            error_text = json.dumps(
                {"status": "error", "message": str(parse_error)},
                ensure_ascii=False,
                indent=2,
            )
            return current_graph_data, {"nodes": [], "edges": []}, {"node_id": None, "edge_key": None}, error_text

    @app.callback(
        Output("selection-store", "data", allow_duplicate=True),
        Output("selection-output", "children"),
        Input("topology-graph", "tapNodeData"),
        Input("topology-graph", "tapEdgeData"),
        State("selection-store", "data"),
        prevent_initial_call=True,
    )
    def capture_selection(
        tapped_node_data: Dict[str, Any] | None,
        tapped_edge_data: Dict[str, Any] | None,
        current_selection: Dict[str, str | None],
    ) -> Tuple[Dict[str, str | None], str]:
        if not dash.ctx.triggered:
            return current_selection, "未选择节点或边"

        triggered_property = dash.ctx.triggered[0]["prop_id"].split(".")[1]
        if triggered_property == "tapNodeData" and tapped_node_data:
            next_selection = {"node_id": tapped_node_data["id"], "edge_key": None}
            selected_node = _id_to_node(tapped_node_data["id"])
            return next_selection, f"当前选中节点: {repr(selected_node)}"

        if triggered_property == "tapEdgeData" and tapped_edge_data:
            edge_key = tapped_edge_data["id"]
            source_node, target_node = _key_to_edge(edge_key)
            next_selection = {"node_id": None, "edge_key": edge_key}
            return next_selection, f"当前选中边: {repr(source_node)} -> {repr(target_node)}"

        return current_selection, "未选择节点或边"

    @app.callback(
        Output("hidden-store", "data", allow_duplicate=True),
        Output("selection-store", "data", allow_duplicate=True),
        Input("hide-node-button", "n_clicks"),
        Input("hide-edge-button", "n_clicks"),
        Input("reset-hidden-button", "n_clicks"),
        State("hidden-store", "data"),
        State("selection-store", "data"),
        prevent_initial_call=True,
    )
    def update_hidden_items(
        _: int,
        __: int,
        ___: int,
        hidden_store_data: Dict[str, List[str]],
        selection_store_data: Dict[str, str | None],
    ) -> Tuple[Dict[str, List[str]], Dict[str, str | None]]:
        hidden_node_set = set(hidden_store_data.get("nodes", []))
        hidden_edge_set = set(hidden_store_data.get("edges", []))
        triggered_id = dash.ctx.triggered_id

        if triggered_id == "reset-hidden-button":
            return {"nodes": [], "edges": []}, {"node_id": None, "edge_key": None}

        if triggered_id == "hide-node-button":
            selected_node_id = selection_store_data.get("node_id")
            if selected_node_id is not None:
                hidden_node_set.add(selected_node_id)
            return (
                {"nodes": sorted(hidden_node_set), "edges": sorted(hidden_edge_set)},
                {"node_id": None, "edge_key": None},
            )

        if triggered_id == "hide-edge-button":
            selected_edge_key = selection_store_data.get("edge_key")
            if selected_edge_key is not None:
                hidden_edge_set.add(selected_edge_key)
            return (
                {"nodes": sorted(hidden_node_set), "edges": sorted(hidden_edge_set)},
                {"node_id": None, "edge_key": None},
            )

        return hidden_store_data, selection_store_data

    @app.callback(
        Output("topology-graph", "elements"),
        Output("analysis-output", "children"),
        Output("suggestion-output", "children"),
        Input("graph-store", "data"),
        Input("hidden-store", "data"),
    )
    def render_graph(
        graph_store_data: Dict[str, Any],
        hidden_store_data: Dict[str, List[str]],
    ) -> Tuple[List[Dict[str, Any]], str, str]:
        if graph_store_data is None:
            return [], "{}", "{}"

        graph_vertices, graph_edges = _deserialize_graph(graph_store_data)
        hidden_nodes = [_id_to_node(item) for item in hidden_store_data.get("nodes", [])]
        hidden_edges = [_key_to_edge(item) for item in hidden_store_data.get("edges", [])]
        snapshot = analyze_graph(
            vertices=graph_vertices,
            edges=graph_edges,
            hidden_nodes=set(hidden_nodes),
            hidden_edges=set(hidden_edges),
        )
        elements = _build_cytoscape_elements(snapshot)
        analysis_text = _format_analysis(snapshot, hidden_nodes=hidden_nodes, hidden_edges=hidden_edges)
        suggestion_text = _format_suggestion(snapshot)
        return elements, analysis_text, suggestion_text

    return app


if __name__ == "__main__":
    create_dash_app().run(debug=True, host="0.0.0.0", port=8050)
