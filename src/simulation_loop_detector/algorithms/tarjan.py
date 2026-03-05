from typing import Dict, Iterable, List, Set

from simulation_loop_detector.types import Edge, NodeId, TarjanResult


def detect_loops_tarjan(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
) -> TarjanResult:
    V = set(vertices)
    E = set(edges)
    for source_node, target_node in E:
        V.add(source_node)
        V.add(target_node)

    AdjacencyList: Dict[NodeId, List[NodeId]] = {node_id: [] for node_id in V}
    for source_node, target_node in E:
        AdjacencyList[source_node].append(target_node)

    DFN: Dict[NodeId, int] = {node_id: 0 for node_id in V}
    LOW: Dict[NodeId, int] = {node_id: 0 for node_id in V}
    Stack: List[NodeId] = []
    InStack: Dict[NodeId, bool] = {node_id: False for node_id in V}
    DetectedLoops: List[List[NodeId]] = []
    Timer = 0

    def StrongConnect(start_node: NodeId) -> None:
        nonlocal Timer

        DFN[start_node] = Timer + 1
        LOW[start_node] = Timer + 1
        Timer = Timer + 1
        Stack.append(start_node)
        InStack[start_node] = True

        for adjacent_node in AdjacencyList[start_node]:
            if DFN[adjacent_node] == 0:
                StrongConnect(adjacent_node)
                LOW[start_node] = min(LOW[start_node], LOW[adjacent_node])
            elif InStack[adjacent_node]:
                LOW[start_node] = min(LOW[start_node], DFN[adjacent_node])

        if LOW[start_node] == DFN[start_node]:
            CurrentSCC: List[NodeId] = []
            while True:
                node_id = Stack.pop()
                InStack[node_id] = False
                CurrentSCC.append(node_id)
                if node_id == start_node:
                    break

            has_self_loop = any((node_id, node_id) in E for node_id in CurrentSCC)
            if len(CurrentSCC) > 1 or has_self_loop:
                DetectedLoops.append(CurrentSCC)

    for start_node in V:
        if DFN[start_node] == 0:
            StrongConnect(start_node)

    return TarjanResult(
        DFN=DFN,
        LOW=LOW,
        Stack=Stack,
        InStack=InStack,
        Timer=Timer,
        DetectedLoops=DetectedLoops,
        AdjacencyList=AdjacencyList,
    )


def extract_loop_edges(
    edges: Iterable[Edge],
    detected_loops: Iterable[Iterable[NodeId]],
) -> Set[Edge]:
    loop_node_groups = [set(loop_nodes) for loop_nodes in detected_loops]
    loop_edges: Set[Edge] = set()
    for source_node, target_node in set(edges):
        for loop_node_group in loop_node_groups:
            if source_node in loop_node_group and target_node in loop_node_group:
                loop_edges.add((source_node, target_node))
                break
    return loop_edges
