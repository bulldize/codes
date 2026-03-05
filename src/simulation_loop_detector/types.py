from dataclasses import dataclass
from typing import Dict, Hashable, List, Optional, Set, Tuple

NodeId = Hashable
Edge = Tuple[NodeId, NodeId]


@dataclass(slots=True)
class GraphData:
    V: Set[NodeId]
    E: Set[Edge]
    AdjacencyList: Dict[NodeId, List[NodeId]]


@dataclass(slots=True)
class KahnResult:
    InDegreeMap: Dict[NodeId, int]
    AdjacencyList: Dict[NodeId, List[NodeId]]
    ProcessQueue: List[NodeId]
    ResultList: List[NodeId]
    SortedCount: int
    HasLoop: bool


@dataclass(slots=True)
class TarjanResult:
    DFN: Dict[NodeId, int]
    LOW: Dict[NodeId, int]
    Stack: List[NodeId]
    InStack: Dict[NodeId, bool]
    Timer: int
    DetectedLoops: List[List[NodeId]]
    AdjacencyList: Dict[NodeId, List[NodeId]]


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
