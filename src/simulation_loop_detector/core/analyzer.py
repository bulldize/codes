from dataclasses import asdict, dataclass
from typing import Iterable, List, Optional, Set

from simulation_loop_detector.algorithms.break_suggestion import suggest_break_edges
from simulation_loop_detector.algorithms.kahn import detect_loop_kahn
from simulation_loop_detector.algorithms.tarjan import detect_loops_tarjan, extract_loop_edges
from simulation_loop_detector.core.graph import normalize_graph
from simulation_loop_detector.types import Edge, NodeId


@dataclass(slots=True)
class AnalysisSnapshot:
    active_vertices: List[NodeId]
    active_edges: List[Edge]
    has_loop: bool
    detected_loops: List[List[NodeId]]
    loop_edges: List[Edge]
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
    """
    Orchestrates the analysis pipeline: normalization, loop detection, and break suggestions.
    """
    # Combined normalization and filtering
    graph = normalize_graph(
        vertices=vertices,
        edges=edges,
        hidden_nodes=hidden_nodes,
        hidden_edges=hidden_edges,
    )

    kahn_res = detect_loop_kahn(graph.v, graph.e)
    tarjan_res = detect_loops_tarjan(graph.v, graph.e)
    suggestion_res = suggest_break_edges(graph.v, graph.e)
    loop_edges = extract_loop_edges(graph.e, tarjan_res.detected_loops)

    return AnalysisSnapshot(
        active_vertices=sorted(graph.v, key=repr),
        active_edges=sorted(graph.e, key=lambda e: (repr(e[0]), repr(e[1]))),
        has_loop=kahn_res.has_loop,
        detected_loops=tarjan_res.detected_loops,
        loop_edges=sorted(loop_edges, key=lambda e: (repr(e[0]), repr(e[1]))),
        suggested_break_edge=suggestion_res.recommended_edge,
        greedy_feedback_arc_set=suggestion_res.greedy_feedback_arc_set,
        breaks_all_loops_after_greedy=suggestion_res.breaks_all_loops,
        kahn_result=asdict(kahn_res),
        tarjan_result=asdict(tarjan_res),
    )
