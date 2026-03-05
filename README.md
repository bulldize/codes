# 仿真模型回环检测与精确定位（Kahn + Tarjan）

## 1. 项目概述

本项目实现了基于有向图的回环检测与精确定位工程：

- **回环检测**：基于 Kahn 拓扑排序流程输出 `HasLoop` 布尔标志；
- **回环定位**：基于 Tarjan 强连通分量提取代数环集合 `DetectedLoops`；
- **代数环筛选**：仅保留“节点数 > 1”或“存在自环”的分量；
- **交互可视化**：支持拓扑图展示、环节点/环边高亮、隐藏节点/边后实时重检；
- **破环建议**：输出建议删除边与贪心反馈弧集结果。

## 2. 快速开始

### 2.1 环境要求

- Python 3.10+

### 2.2 安装依赖

```bash
pip install -r requirements.txt
```

### 2.3 运行可视化界面

```bash
python3 run_app.py
```

启动后访问：`http://127.0.0.1:8050`

### 2.4 运行测试

```bash
python3 run_tests.py
```

## 3. 输入格式

### 3.1 边输入（主格式）

支持以下每行一种边表示方式：

- `A,B`
- `A->B`
- `A B`

节点支持可哈希类型，当前解析器优先识别整数（如 `1`），其余按字符串处理（如 `A`）。

### 3.2 点输入

可选输入，支持空格/逗号/换行分隔。若省略，系统会自动从边集合推导节点集合。

## 4. 功能说明

- **构建/更新图**：根据输入重建图数据；
- **点击节点/边选择**：用于后续隐藏操作；
- **隐藏选中节点/边**：从当前激活图中移除并实时重检；
- **重置隐藏**：恢复原图；
- **检测结果输出**：`HasLoop`、`DetectedLoops`、`LoopEdges`、激活图/隐藏集；
- **破环建议输出**：建议删除边、贪心反馈弧集及其破环结果。

## 5. 项目结构

```text
.
├── README.md
├── pyproject.toml
├── requirements.txt
├── run_app.py
├── run_tests.py
├── src
│   └── simulation_loop_detector
│       ├── __init__.py
│       ├── io_parser.py
│       ├── types.py
│       ├── algorithms
│       │   ├── kahn.py
│       │   ├── tarjan.py
│       │   └── break_suggestion.py
│       ├── core
│       │   ├── graph.py
│       │   └── analyzer.py
│       └── visualization
│           └── dash_app.py
├── tests
│   └── test_algorithms.py
├── tech-stack.md
├── implementation-plan.md
└── memory-bank
    ├── product-requirements.md
    ├── tech-stack.md
    ├── implementation-plan.md
    ├── architecture.md
    ├── progress.md
    └── context-snapshot.md
```

## 6. 文档导航

- 技术栈说明：`tech-stack.md`
- 实施计划：`implementation-plan.md`
- 记忆库：`memory-bank/`
