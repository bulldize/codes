from simulation_loop_detector.algorithms.break_suggestion import suggest_break_edges
from simulation_loop_detector.algorithms.kahn import detect_loop_kahn
from simulation_loop_detector.algorithms.tarjan import detect_loops_tarjan
from simulation_loop_detector.core.analyzer import analyze_graph


def test_kahn_detects_no_loop() -> None:
    vertices = [1, 2, 3, 4]
    edges = [(1, 2), (2, 3), (3, 4)]
    kahn_result = detect_loop_kahn(vertices, edges)
    assert kahn_result.has_loop is False
    assert kahn_result.sorted_count == 4


def test_kahn_detects_loop() -> None:
    vertices = [1, 2, 3]
    edges = [(1, 2), (2, 3), (3, 1)]
    kahn_result = detect_loop_kahn(vertices, edges)
    assert kahn_result.has_loop is True


def test_tarjan_detects_cycle_and_self_loop() -> None:
    vertices = ["A", "B", "C", "D"]
    edges = [("A", "B"), ("B", "A"), ("C", "C"), ("D", "A")]
    tarjan_result = detect_loops_tarjan(vertices, edges)
    detected_loop_sets = {frozenset(loop_nodes) for loop_nodes in tarjan_result.detected_loops}
    assert frozenset({"A", "B"}) in detected_loop_sets
    assert frozenset({"C"}) in detected_loop_sets


def test_break_suggestion_recommends_loop_edge() -> None:
    vertices = ["A", "B", "C", "D"]
    edges = [("A", "B"), ("B", "C"), ("C", "A"), ("C", "D")]
    suggestion_result = suggest_break_edges(vertices, edges)
    assert suggestion_result.recommended_edge in {("A", "B"), ("B", "C"), ("C", "A")}
    assert len(suggestion_result.candidate_rankings) >= 1


def test_hidden_edge_triggers_reanalysis() -> None:
    vertices = ["A", "B", "C"]
    edges = [("A", "B"), ("B", "C"), ("C", "A")]
    before_snapshot = analyze_graph(vertices=vertices, edges=edges)
    after_snapshot = analyze_graph(vertices=vertices, edges=edges, hidden_edges={("A", "B")})
    assert before_snapshot.has_loop is True
    assert after_snapshot.has_loop is False
