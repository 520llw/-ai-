#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
象棋人机对战游戏启动脚本
"""
import sys
import os

# 设置显示环境（如果需要）
if 'DISPLAY' not in os.environ:
    # 尝试常见的显示设置
    for display in [':0.0', ':0', ':10.0']:
        os.environ['DISPLAY'] = display
        break

# 添加 core 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

print(f"DISPLAY 环境变量: {os.environ.get('DISPLAY', '未设置')}")
print("正在启动游戏...")

from main import ChessGameGUI

if __name__ == "__main__":
    try:
        print("初始化游戏界面...")
        game = ChessGameGUI()
        print("游戏窗口已创建，开始运行...")
        game.run()
    except KeyboardInterrupt:
        print("\n游戏已退出")
        sys.exit(0)
    except Exception as e:
        print(f"运行错误: {e}")
        import traceback
        traceback.print_exc()
        print("\n提示：如果看不到窗口，可能是显示环境问题。")
        print("如果是远程连接，请确保启用了 X11 转发（ssh -X）")
        sys.exit(1)

