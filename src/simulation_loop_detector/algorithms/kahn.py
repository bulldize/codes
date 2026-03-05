from collections import deque
from typing import Dict, Iterable, List

from simulation_loop_detector.types import Edge, KahnResult, NodeId


def detect_loop_kahn(
    vertices: Iterable[NodeId],
    edges: Iterable[Edge],
) -> KahnResult:
    """
    Kahn's algorithm for topological sorting and loop detection.
    """
    v_set = set(vertices)
    e_set = set(edges)
    for u, v in e_set:
        v_set.add(u)
        v_set.add(v)

    in_degree = {node: 0 for node in v_set}
    adj = {node: [] for node in v_set}
    
    for u, v in e_set:
        adj[u].append(v)
        in_degree[v] += 1

    queue = deque([node for node in v_set if in_degree[node] == 0])
    result_list: List[NodeId] = []
    sorted_count = 0

    while queue:
        curr = queue.popleft()
        result_list.append(curr)
        sorted_count += 1

        for neighbor in adj[curr]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)

    has_loop = sorted_count < len(v_set)

    return KahnResult(
        in_degree_map=in_degree,
        adjacency_list=adj,
        process_queue=list(queue),
        result_list=result_list,
        sorted_count=sorted_count,
        has_loop=has_loop,
    )
