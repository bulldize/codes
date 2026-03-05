from collections import deque
from typing import Dict, Iterable, List, Tuple

from simulation_loop_detector.types import Edge, KahnResult, NodeId


def detect_loop_kahn(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
) -> KahnResult:
    V = set(vertices)
    E = set(edges)
    for source_node, target_node in E:
        V.add(source_node)
        V.add(target_node)

    InDegreeMap: Dict[NodeId, int] = {block: 0 for block in V}
    AdjacencyList: Dict[NodeId, List[NodeId]] = {block: [] for block in V}
    ProcessQueue = deque()
    ResultList: List[NodeId] = []
    SortedCount = 0

    for Source, Target in E:
        AdjacencyList[Source].append(Target)
        InDegreeMap[Target] = InDegreeMap[Target] + 1

    for Block in V:
        if InDegreeMap[Block] == 0:
            ProcessQueue.append(Block)

    while ProcessQueue:
        Current = ProcessQueue.popleft()
        ResultList.append(Current)
        SortedCount = SortedCount + 1

        for Next in AdjacencyList[Current]:
            InDegreeMap[Next] = InDegreeMap[Next] - 1
            if InDegreeMap[Next] == 0:
                ProcessQueue.append(Next)

    TotalNodes = len(V)
    HasLoop = SortedCount < TotalNodes

    return KahnResult(
        InDegreeMap=InDegreeMap,
        AdjacencyList=AdjacencyList,
        ProcessQueue=list(ProcessQueue),
        ResultList=ResultList,
        SortedCount=SortedCount,
        HasLoop=HasLoop,
    )
