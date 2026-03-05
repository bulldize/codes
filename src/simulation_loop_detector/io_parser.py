import re
from typing import Iterable, List, Sequence, Tuple

from simulation_loop_detector.types import Edge, NodeId


def parse_node_token(token: str) -> NodeId:
    stripped_token = token.strip()
    if stripped_token == "":
        raise ValueError("空节点标识")
    if re.fullmatch(r"[+-]?\d+", stripped_token):
        return int(stripped_token)
    return stripped_token


def parse_vertices_text(vertices_text: str | None) -> List[NodeId]:
    if not vertices_text:
        return []
    node_items: List[NodeId] = []
    for raw_line in vertices_text.splitlines():
        line_content = raw_line.strip()
        if not line_content:
            continue
        for part_item in re.split(r"[,，\s]+", line_content):
            part_item = part_item.strip()
            if not part_item:
                continue
            node_items.append(parse_node_token(part_item))
    return node_items


def parse_edges_text(edges_text: str | None) -> List[Edge]:
    if not edges_text:
        return []

    edge_items: List[Edge] = []
    for index_value, raw_line in enumerate(edges_text.splitlines(), start=1):
        line_content = raw_line.strip()
        if not line_content:
            continue
        source_text: str
        target_text: str
        if "->" in line_content:
            source_text, target_text = line_content.split("->", maxsplit=1)
        elif "," in line_content:
            source_text, target_text = line_content.split(",", maxsplit=1)
        elif "，" in line_content:
            source_text, target_text = line_content.split("，", maxsplit=1)
        else:
            split_items = re.split(r"\s+", line_content)
            if len(split_items) != 2:
                raise ValueError(f"第 {index_value} 行边格式非法: {line_content}")
            source_text, target_text = split_items[0], split_items[1]

        source_node = parse_node_token(source_text)
        target_node = parse_node_token(target_text)
        edge_items.append((source_node, target_node))
    return edge_items


def stringify_node_list(node_items: Sequence[NodeId]) -> List[str]:
    return [repr(node_item) for node_item in node_items]


def stringify_edge_list(edge_items: Iterable[Tuple[NodeId, NodeId]]) -> List[str]:
    return [f"{repr(source_node)} -> {repr(target_node)}" for source_node, target_node in edge_items]
