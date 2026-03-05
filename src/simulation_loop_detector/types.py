from dataclasses import dataclass
from typing import Dict, Hashable, List, Optional, Set, Tuple

NodeId = Hashable
Edge = Tuple[NodeId, NodeId]


@dataclass(slots=True)
class GraphData:
    v: Set[NodeId]
    e: Set[Edge]
    adjacency_list: Dict[NodeId, List[NodeId]]


@dataclass(slots=True)
class KahnResult:
    in_degree_map: Dict[NodeId, int]
    adjacency_list: Dict[NodeId, List[NodeId]]
    process_queue: List[NodeId]
    result_list: List[NodeId]
    sorted_count: int
    has_loop: bool


@dataclass(slots=True)
class TarjanResult:
    dfn: Dict[NodeId, int]
    low: Dict[NodeId, int]
    stack: List[NodeId]
    in_stack: Set[NodeId]
    timer: int
    detected_loops: List[List[NodeId]]
    adjacency_list: Dict[NodeId, List[NodeId]]


@dataclass(slots=True)
class BreakEdgeCandidate:
    edge: Edge
    remaining_loop_count: int
    remaining_loop_nodes: int
    eliminated_loops: int
    breaks_all_loops: bool


@dataclass(slots=True)
class BreakSuggestionResult:
    recommended_edge: Optional[Edge]
    candidate_rankings: List[BreakEdgeCandidate]
    greedy_feedback_arc_set: List[Edge]
    breaks_all_loops: bool
