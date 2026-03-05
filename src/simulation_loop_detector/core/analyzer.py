from dataclasses import asdict, dataclass
from typing import Iterable, List, Optional, Set

from simulation_loop_detector.algorithms.break_suggestion import suggest_break_edges
from simulation_loop_detector.algorithms.kahn import detect_loop_kahn
from simulation_loop_detector.algorithms.tarjan import detect_loops_tarjan, extract_loop_edges
from simulation_loop_detector.core.graph import apply_hidden_filters, normalize_graph
from simulation_loop_detector.types import Edge, NodeId


@dataclass(slots=True)
class AnalysisSnapshot:
    active_vertices: List[NodeId]
    active_edges: List[Edge]
    HasLoop: bool
    DetectedLoops: List[List[NodeId]]
    LoopEdges: List[Edge]
    suggested_break_edge: Optional[Edge]
    greedy_feedback_arc_set: List[Edge]
    breaks_all_loops_after_greedy: bool
    kahn_result: dict
    tarjan_result: dict


def analyze_graph(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
    hidden_nodes: Optional[Set[NodeId]] = None,
    hidden_edges: Optional[Set[Edge]] = None,
) -> AnalysisSnapshot:
    normalized_graph = normalize_graph(vertices, edges)
    filtered_graph = apply_hidden_filters(
        vertices=normalized_graph.V,
        edges=normalized_graph.E,
        hidden_nodes=hidden_nodes or set(),
        hidden_edges=hidden_edges or set(),
    )

    kahn_result = detect_loop_kahn(filtered_graph.V, filtered_graph.E)
    tarjan_result = detect_loops_tarjan(filtered_graph.V, filtered_graph.E)
    suggestion_result = suggest_break_edges(filtered_graph.V, filtered_graph.E)
    loop_edges = extract_loop_edges(filtered_graph.E, tarjan_result.DetectedLoops)

    return AnalysisSnapshot(
        active_vertices=sorted(filtered_graph.V, key=repr),
        active_edges=sorted(filtered_graph.E, key=lambda edge: (repr(edge[0]), repr(edge[1]))),
        HasLoop=kahn_result.HasLoop,
        DetectedLoops=tarjan_result.DetectedLoops,
        LoopEdges=sorted(loop_edges, key=lambda edge: (repr(edge[0]), repr(edge[1]))),
        suggested_break_edge=suggestion_result.recommended_edge,
        greedy_feedback_arc_set=suggestion_result.greedy_feedback_arc_set,
        breaks_all_loops_after_greedy=suggestion_result.breaks_all_loops,
        kahn_result=asdict(kahn_result),
        tarjan_result=asdict(tarjan_result),
    )
