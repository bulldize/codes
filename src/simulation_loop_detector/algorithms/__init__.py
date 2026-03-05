from .break_suggestion import suggest_break_edges
from .kahn import detect_loop_kahn
from .tarjan import detect_loops_tarjan, extract_loop_edges

__all__ = [
    "detect_loop_kahn",
    "detect_loops_tarjan",
    "extract_loop_edges",
    "suggest_break_edges",
]
