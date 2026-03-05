# 产品需求（PRD）

## 一句话目标

构建一个可运行的 Python 工程，用于仿真模型有向图的回环检测、代数环精确定位、可视化交互与破环建议输出。

## 非目标

- 不做数据库持久化；
- 不做多用户登录与权限系统；
- 不实现分布式计算与超大规模图优化。

## 目标用户

- 仿真模型开发与验证工程师；
- 回环故障排查人员；
- 算法验证与测试人员。

## 核心场景

1. 导入节点/边后快速判断是否存在回环；
2. 定位具体代数环节点集合；
3. 在可视化界面隐藏节点/边后实时重检；
4. 获取建议取消边以加速破环。

## 输入与输出

### 输入

- `edges: list[tuple[src, dst]]`（主格式）；
- `vertices: list[node]`（可选）。

### 输出

- `HasLoop: bool`；
- `DetectedLoops: list[list[node]]`；
- `LoopEdges: list[edge]`；
- `SuggestedBreakEdge` 与 `GreedyFeedbackArcSet`。

## 验收标准

- Kahn 与 Tarjan 流程正确执行；
- Tarjan 仅保留“多节点 SCC 或自环 SCC”；
- 可视化支持选择、隐藏、重置与实时重检；
- 提供可解释的破环建议结果；
- 自动化测试可通过。
