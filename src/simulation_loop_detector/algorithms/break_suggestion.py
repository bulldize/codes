from typing import Iterable, List, Set, Tuple

from simulation_loop_detector.algorithms.kahn import detect_loop_kahn
from simulation_loop_detector.algorithms.tarjan import detect_loops_tarjan, extract_loop_edges
from simulation_loop_detector.types import BreakEdgeCandidate, BreakSuggestionResult, Edge, NodeId


def _edge_sort_key(edge: Edge) -> Tuple[str, str]:
    return (repr(edge[0]), repr(edge[1]))


def _evaluate_edge_removal(
    vertices: Set[NodeId],
    edges: Set[Edge],
    edge_to_remove: Edge,
    original_loop_count: int,
) -> BreakEdgeCandidate:
    filtered_edges = {edge for edge in edges if edge != edge_to_remove}
    tarjan_result = detect_loops_tarjan(vertices, filtered_edges)
    loop_count_after = len(tarjan_result.DetectedLoops)
    loop_nodes_after = sum(len(loop_nodes) for loop_nodes in tarjan_result.DetectedLoops)
    kahn_result = detect_loop_kahn(vertices, filtered_edges)

    return BreakEdgeCandidate(
        edge=edge_to_remove,
        remaining_loop_count=loop_count_after,
        remaining_loop_nodes=loop_nodes_after,
        eliminated_loops=original_loop_count - loop_count_after,
        breaks_all_loops=not kahn_result.HasLoop,
    )


def _select_best_candidate(candidates: List[BreakEdgeCandidate]) -> BreakEdgeCandidate:
    return min(
        candidates,
        key=lambda candidate: (
            candidate.remaining_loop_count,
            candidate.remaining_loop_nodes,
            -candidate.eliminated_loops,
            _edge_sort_key(candidate.edge),
        ),
    )


def _greedy_feedback_arc_set(vertices: Set[NodeId], edges: Set[Edge]) -> List[Edge]:
    working_edges = set(edges)
    removed_edges: List[Edge] = []

    while detect_loop_kahn(vertices, working_edges).HasLoop:
        tarjan_result = detect_loops_tarjan(vertices, working_edges)
        candidate_edge_set = extract_loop_edges(working_edges, tarjan_result.DetectedLoops)
        if not candidate_edge_set:
            break

        candidate_items = [
            _evaluate_edge_removal(
                vertices=vertices,
                edges=working_edges,
                edge_to_remove=edge_item,
                original_loop_count=len(tarjan_result.DetectedLoops),
            )
            for edge_item in sorted(candidate_edge_set, key=_edge_sort_key)
        ]
        best_candidate = _select_best_candidate(candidate_items)
        removed_edges.append(best_candidate.edge)
        working_edges.remove(best_candidate.edge)

    return removed_edges


def suggest_break_edges(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
) -> BreakSuggestionResult:
    normalized_vertices = set(vertices)
    normalized_edges = set(edges)
    for source_node, target_node in normalized_edges:
        normalized_vertices.add(source_node)
        normalized_vertices.add(target_node)

    tarjan_result = detect_loops_tarjan(normalized_vertices, normalized_edges)
    if not tarjan_result.DetectedLoops:
        return BreakSuggestionResult(
            recommended_edge=None,
            candidate_rankings=[],
            greedy_feedback_arc_set=[],
            breaks_all_loops=True,
        )

    candidate_edge_set = extract_loop_edges(normalized_edges, tarjan_result.DetectedLoops)
    candidate_rankings = [
        _evaluate_edge_removal(
            vertices=normalized_vertices,
            edges=normalized_edges,
            edge_to_remove=edge_item,
            original_loop_count=len(tarjan_result.DetectedLoops),
        )
        for edge_item in sorted(candidate_edge_set, key=_edge_sort_key)
    ]
    candidate_rankings.sort(
        key=lambda candidate: (
            candidate.remaining_loop_count,
            candidate.remaining_loop_nodes,
            -candidate.eliminated_loops,
            _edge_sort_key(candidate.edge),
        ),
    )

    greedy_feedback_arc_set = _greedy_feedback_arc_set(normalized_vertices, normalized_edges)
    edge_set_after_greedy = {
        edge_item for edge_item in normalized_edges if edge_item not in set(greedy_feedback_arc_set)
    }
    breaks_all_loops = not detect_loop_kahn(normalized_vertices, edge_set_after_greedy).HasLoop

    recommended_edge = candidate_rankings[0].edge if candidate_rankings else None
    return BreakSuggestionResult(
        recommended_edge=recommended_edge,
        candidate_rankings=candidate_rankings,
        greedy_feedback_arc_set=greedy_feedback_arc_set,
        breaks_all_loops=breaks_all_loops,
    )
