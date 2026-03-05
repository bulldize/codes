# Memory Bank - 架构说明

## 总体分层

1. **输入层**：`io_parser.py`
2. **算法层**：`algorithms/`
3. **核心编排层**：`core/`
4. **展示层**：`visualization/dash_app.py`

## 模块 I/O

### 模块 A：图规范化（`core/graph.py`）

- 输入：`vertices`、`edges`、隐藏集合；
- 处理：节点补全、邻接表构建、隐藏过滤；
- 输出：`GraphData(V, E, AdjacencyList)`。

### 模块 B：Kahn 检测（`algorithms/kahn.py`）

- 输入：`V`、`E`；
- 处理：构建 `InDegreeMap` + 拓扑处理队列；
- 输出：`KahnResult(..., HasLoop)`。

### 模块 C：Tarjan 定位（`algorithms/tarjan.py`）

- 输入：`V`、`E`；
- 处理：`DFN/LOW/Stack/InStack/Timer` 深搜与 SCC 提取；
- 输出：`TarjanResult(..., DetectedLoops)`。

### 模块 D：破环建议（`algorithms/break_suggestion.py`）

- 输入：`V`、`E`；
- 处理：候选边移除评估 + 贪心反馈弧集；
- 输出：`BreakSuggestionResult`。

### 模块 E：统一分析（`core/analyzer.py`）

- 输入：原始图 + 隐藏集合；
- 处理：调用 A/B/C/D，拼装快照；
- 输出：`AnalysisSnapshot`（界面直接消费）。

### 模块 F：交互可视化（`visualization/dash_app.py`）

- 输入：文本图数据、用户点击事件；
- 处理：解析、状态存储、调用统一分析、图元素重绘；
- 输出：实时图面 + JSON 检测结果 + 破环建议。

## 关键数据结构映射

- Kahn：`InDegreeMap`、`AdjacencyList`、`ProcessQueue`、`ResultList`、`SortedCount`；
- Tarjan：`DFN`、`LOW`、`Stack`、`InStack`、`Timer`；
- 结果：`DetectedLoops`、`LoopEdges`、`SuggestedBreakEdge`。
