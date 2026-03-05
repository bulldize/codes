from typing import Iterable, List, Set, Tuple

from simulation_loop_detector.algorithms.kahn import detect_loop_kahn
from simulation_loop_detector.algorithms.tarjan import detect_loops_tarjan, extract_loop_edges
from simulation_loop_detector.types import BreakEdgeCandidate, BreakSuggestionResult, Edge, NodeId


def _edge_sort_key(edge: Edge) -> Tuple[str, str]:
    """
    Ensures stable sorting for idempotent algorithm results.
    """
    return (str(edge[0]), str(edge[1]))


def _evaluate_edge_removal(
    vertices: Set[NodeId],
    edges: Set[Edge],
    edge_to_remove: Edge,
    original_loop_count: int,
) -> BreakEdgeCandidate:
    filtered_edges = {edge for edge in edges if edge != edge_to_remove}
    tarjan_res = detect_loops_tarjan(vertices, filtered_edges)
    loop_count_after = len(tarjan_res.detected_loops)
    loop_nodes_after = sum(len(loop_nodes) for loop_nodes in tarjan_res.detected_loops)
    kahn_res = detect_loop_kahn(vertices, filtered_edges)

    return BreakEdgeCandidate(
        edge=edge_to_remove,
        remaining_loop_count=loop_count_after,
        remaining_loop_nodes=loop_nodes_after,
        eliminated_loops=original_loop_count - loop_count_after,
        breaks_all_loops=not kahn_res.has_loop,
    )


def _select_best_candidate(candidates: List[BreakEdgeCandidate]) -> BreakEdgeCandidate:
    return min(
        candidates,
        key=lambda c: (
            c.remaining_loop_count,
            c.remaining_loop_nodes,
            -c.eliminated_loops,
            _edge_sort_key(c.edge),
        ),
    )


def _greedy_feedback_arc_set(vertices: Set[NodeId], edges: Set[Edge]) -> List[Edge]:
    working_edges = set(edges)
    removed_edges: List[Edge] = []

    while detect_loop_kahn(vertices, working_edges).has_loop:
        tarjan_res = detect_loops_tarjan(vertices, working_edges)
        candidate_edge_set = extract_loop_edges(working_edges, tarjan_res.detected_loops)
        if not candidate_edge_set:
            break

        candidate_items = [
            _evaluate_edge_removal(
                vertices=vertices,
                edges=working_edges,
                edge_to_remove=edge_item,
                original_loop_count=len(tarjan_res.detected_loops),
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
    v_set = set(vertices)
    e_set = set(edges)
    for u, v in e_set:
        v_set.add(u)
        v_set.add(v)

    tarjan_res = detect_loops_tarjan(v_set, e_set)
    if not tarjan_res.detected_loops:
        return BreakSuggestionResult(
            recommended_edge=None,
            candidate_rankings=[],
            greedy_feedback_arc_set=[],
            breaks_all_loops=True,
        )

    candidate_edge_set = extract_loop_edges(e_set, tarjan_res.detected_loops)
    candidate_rankings = [
        _evaluate_edge_removal(
            vertices=v_set,
            edges=e_set,
            edge_to_remove=edge_item,
            original_loop_count=len(tarjan_res.detected_loops),
        )
        for edge_item in sorted(candidate_edge_set, key=_edge_sort_key)
    ]
    candidate_rankings.sort(
        key=lambda c: (
            c.remaining_loop_count,
            c.remaining_loop_nodes,
            -c.eliminated_loops,
            _edge_sort_key(c.edge),
        ),
    )

    greedy_fas = _greedy_feedback_arc_set(v_set, e_set)
    edge_set_after_greedy = {
        e for e in e_set if e not in set(greedy_fas)
    }
    breaks_all_loops = not detect_loop_kahn(v_set, edge_set_after_greedy).has_loop

    recommended_edge = candidate_rankings[0].edge if candidate_rankings else None
    return BreakSuggestionResult(
        recommended_edge=recommended_edge,
        candidate_rankings=candidate_rankings,
        greedy_feedback_arc_set=greedy_fas,
        breaks_all_loops=breaks_all_loops,
    )
