# 中国象棋人机对战游戏

这是一个基于 Python 和 Pygame 开发的中国象棋人机对战游戏。

## 功能特点

- 完整的中国象棋规则实现
- AI 对手（使用 Minimax + Alpha-Beta 剪枝算法）
- 图形化界面（Pygame）
- 支持鼠标操作

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行游戏

### 方法一：使用启动脚本（推荐）

```bash
python run_game.py
```

### 方法二：直接运行

```bash
cd core
python main.py
```

## 游戏说明

- **玩家**：控制红方（先手）
- **AI**：控制黑方（后手）
- **操作**：点击棋子选中，再点击目标位置移动
- **规则**：遵循标准中国象棋规则

## 项目结构

```
.
├── core/              # 核心代码
│   ├── main.py        # 前端 GUI（Pygame）
│   └── xiangqi_engine.py  # 后端引擎（棋盘逻辑 + AI）
├── requirements.txt   # 依赖包
├── run_game.py        # 启动脚本
└── README.md          # 说明文档
```

## 技术栈

- Python 3
- Pygame（图形界面）
- Minimax + Alpha-Beta 剪枝（AI 算法）

