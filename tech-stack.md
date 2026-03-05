# 技术栈说明

## 1. 语言与运行时

- Python 3.10+

## 2. 核心依赖

- `networkx`：有向图建模、布局计算；
- `dash`：交互式 Web 界面框架；
- `dash-cytoscape`：图可视化与前端交互组件；
- `pytest`：测试执行框架。

## 3. 模块分层

- `algorithms/`：Kahn、Tarjan、破环建议；
- `core/`：图归一化、隐藏过滤、统一分析快照；
- `visualization/`：交互式界面回调与图渲染；
- `io_parser.py`：输入解析与字符串化；
- `types.py`：统一数据结构定义。

## 4. 约束映射

- Kahn 实现使用伪代码同名结构：`InDegreeMap`、`AdjacencyList`、`ProcessQueue`、`ResultList`、`SortedCount`；
- Tarjan 实现使用伪代码同名结构：`DFN`、`LOW`、`Stack`、`InStack`、`Timer`；
- 代数环筛选严格执行：`len(CurrentSCC) > 1` 或存在自环。
