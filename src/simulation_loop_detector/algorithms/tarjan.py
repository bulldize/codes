from typing import Dict, Iterable, List, Set

from simulation_loop_detector.types import Edge, NodeId, TarjanResult


def detect_loops_tarjan(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
) -> TarjanResult:
    """
    Iterative implementation of Tarjan's SCC algorithm to avoid RecursionError
    for large-scale simulation graphs.
    """
    v_set = set(vertices)
    e_set = set(edges)
    for u, v in e_set:
        v_set.add(u)
        v_set.add(v)

    adj = {node: [] for node in v_set}
    for u, v in e_set:
        adj[u].append(v)

    dfn: Dict[NodeId, int] = {}
    low: Dict[NodeId, int] = {}
    stack: List[NodeId] = []
    in_stack: Set[NodeId] = set()
    detected_loops: List[List[NodeId]] = []
    timer = 0

    for start_node in v_set:
        if start_node in dfn:
            continue

        # (node, next_neighbor_index)
        call_stack: List[List] = [[start_node, 0]]
        while call_stack:
            curr_node, adj_idx = call_stack[-1]

            if adj_idx == 0:
                timer += 1
                dfn[curr_node] = low[curr_node] = timer
                stack.append(curr_node)
                in_stack.add(curr_node)

            found_neighbor = False
            for i in range(adj_idx, len(adj[curr_node])):
                neighbor = adj[curr_node][i]
                call_stack[-1][1] = i + 1  # Update index for next time

                if neighbor not in dfn:
                    call_stack.append([neighbor, 0])
                    found_neighbor = True
                    break
                elif neighbor in in_stack:
                    low[curr_node] = min(low[curr_node], dfn[neighbor])

            if found_neighbor:
                continue

            # Post-order: update low link and check for SCC
            if low[curr_node] == dfn[curr_node]:
                scc = []
                while True:
                    node = stack.pop()
                    in_stack.remove(node)
                    scc.append(node)
                    if node == curr_node:
                        break
                
                # A loop is an SCC with size > 1 OR a self-loop
                has_self_loop = (curr_node, curr_node) in e_set
                if len(scc) > 1 or has_self_loop:
                    detected_loops.append(scc)

            # Pop current node and update caller's low link
            call_stack.pop()
            if call_stack:
                caller_node = call_stack[-1][0]
                low[caller_node] = min(low[caller_node], low[curr_node])

    return TarjanResult(
        dfn=dfn,
        low=low,
        stack=stack,
        in_stack=in_stack,
        timer=timer,
        detected_loops=detected_loops,
        adjacency_list=adj,
    )


def extract_loop_edges(
    edges: Iterable[Edge],
    detected_loops: Iterable[Iterable[NodeId]],
) -> Set[Edge]:
    loop_node_groups = [set(loop_nodes) for loop_nodes in detected_loops]
    loop_edges: Set[Edge] = set()
    for u, v in set(edges):
        for group in loop_node_groups:
            if u in group and v in group:
                loop_edges.add((u, v))
                break
    return loop_edges
