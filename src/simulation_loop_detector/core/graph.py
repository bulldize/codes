from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Set, Tuple

from simulation_loop_detector.types import Edge, GraphData, NodeId


def normalize_graph(
    vertices: Optional[Iterable[NodeId]],
    edges: Iterable[Tuple[NodeId, NodeId]],
) -> GraphData:
    normalized_edges: Set[Edge] = set()
    normalized_vertices: Set[NodeId] = set(vertices or [])
    for source_node, target_node in edges:
        normalized_edges.add((source_node, target_node))
        normalized_vertices.add(source_node)
        normalized_vertices.add(target_node)

    AdjacencyList: Dict[NodeId, List[NodeId]] = defaultdict(list)
    for node_id in normalized_vertices:
        AdjacencyList[node_id]
    for source_node, target_node in normalized_edges:
        AdjacencyList[source_node].append(target_node)

    return GraphData(
        V=normalized_vertices,
        E=normalized_edges,
        AdjacencyList=dict(AdjacencyList),
    )


def apply_hidden_filters(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
    hidden_nodes: Optional[Set[NodeId]] = None,
    hidden_edges: Optional[Set[Edge]] = None,
) -> GraphData:
    hidden_nodes = hidden_nodes or set()
    hidden_edges = hidden_edges or set()

    filtered_vertices = {node_id for node_id in vertices if node_id not in hidden_nodes}
    filtered_edges = {
        edge
        for edge in edges
        if edge[0] not in hidden_nodes
        and edge[1] not in hidden_nodes
        and edge not in hidden_edges
    }
    for source_node, target_node in filtered_edges:
        filtered_vertices.add(source_node)
        filtered_vertices.add(target_node)

    return normalize_graph(filtered_vertices, filtered_edges)
