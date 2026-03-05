from collections import defaultdict
from typing import Dict, Iterable, List, Optional, Set, Tuple

from simulation_loop_detector.types import Edge, GraphData, NodeId


def normalize_graph(
    vertices: Optional[Iterable[NodeId]] = None,
    edges: Optional[Iterable[Tuple[NodeId, NodeId]]] = None,
    hidden_nodes: Optional[Set[NodeId]] = None,
    hidden_edges: Optional[Set[Edge]] = None,
) -> GraphData:
    """
    Standardizes graph representation while applying filters and ensuring type consistency.
    """
    hidden_nodes = hidden_nodes or set()
    hidden_edges = hidden_edges or set()

    normalized_vertices: Set[NodeId] = set()
    if vertices:
        normalized_vertices.update(v for v in vertices if v not in hidden_nodes)

    normalized_edges: Set[Edge] = set()
    if edges:
        for u, v in edges:
            if u in hidden_nodes or v in hidden_nodes or (u, v) in hidden_edges:
                continue
            normalized_edges.add((u, v))
            normalized_vertices.add(u)
            normalized_vertices.add(v)

    adjacency_list: Dict[NodeId, List[NodeId]] = {v: [] for v in normalized_vertices}
    for u, v in normalized_edges:
        adjacency_list[u].append(v)

    return GraphData(
        v=normalized_vertices,
        e=normalized_edges,
        adjacency_list=adjacency_list,
    )
