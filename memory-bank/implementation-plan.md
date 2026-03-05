# Memory Bank - 实施计划快照

## Step 1：搭建工程目录

- 新建 `algorithms/`、`core/`、`visualization/`、`tests/`；
- 建立运行入口与测试入口。

## Step 2：实现核心算法

- 完成 `detect_loop_kahn`；
- 完成 `detect_loops_tarjan`；
- 完成代数环筛选逻辑；
- 完成 `suggest_break_edges`。

## Step 3：实现交互可视化

- Dash 页面结构；
- Cytoscape 图渲染；
- 点/边选择与隐藏；
- 隐藏后实时回环重检。

## Step 4：测试与回归

- 验证无环/有环检测；
- 验证 Tarjan 多节点环与自环；
- 验证隐藏边后状态变化；
- 验证破环建议输出有效。

## 当前状态

- 所有步骤已完成；
- 测试入口通过。
