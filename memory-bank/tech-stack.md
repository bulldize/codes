# Memory Bank - 技术栈快照

## 语言与框架

- Python 3.10+
- Dash + Dash Cytoscape

## 图与算法工具

- NetworkX（布局与图建模辅助）

## 测试工具

- Pytest

## 关键实现约束

- 数据结构命名与语义必须贴合伪代码；
- Tarjan 筛选必须保留：
  - `len(CurrentSCC) > 1`，或
  - SCC 中任一节点存在自环边 `(v, v)`。
