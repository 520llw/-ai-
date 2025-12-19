#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化测试：验证"牺牲也有作用"逻辑
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_simple():
    print("=" * 60)
    print("简化测试：牺牲也要有作用")
    print("=" * 60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 1. 检查初始状态
    print(f"\n1. 初始状态 (4,4) 可见性: {board.red_explored[4][4]}")
    
    # 2. 移动红兵 (6,4) -> (5,4)
    print("\n2. 移动红兵 (6,4) -> (5,4)...")
    board.make_move(((6,4), (5,4)))
    
    # 检查兵周围 3x3 区域是否被点亮
    print("\n   兵在 (5,4) 时，周围 3x3 区域应该被点亮：")
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            nr, nc = 5 + dr, 4 + dc
            if 0 <= nr < 10 and 0 <= nc < 9:
                visible = board.red_explored[nr][nc]
                status = "✅" if visible else "❌"
                print(f"   {status} ({nr},{nc}): {visible}")
    
    # 3. 兵再前进 (5,4) -> (4,4)
    print("\n3. 兵前进到 (5,4) -> (4,4)...")
    board.make_move(((5,4), (4,4)))
    
    # 检查兵在新位置周围 3x3 区域
    print("\n   兵在 (4,4) 时，周围 3x3 区域应该被点亮：")
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            nr, nc = 4 + dr, 4 + dc
            if 0 <= nr < 10 and 0 <= nc < 9:
                visible = board.red_explored[nr][nc]
                status = "✅" if visible else "❌"
                print(f"   {status} ({nr},{nc}): {visible}")
    
    # 4. 关键测试：模拟兵被吃掉
    print("\n4. 模拟黑方吃掉红兵...")
    # 先手动设置一个黑方棋子来吃兵
    board.board[3][4] = 'p'  # 黑卒在 (3,4)
    board.turn = BLACK
    board.make_move(((3,4), (4,4)))  # 黑卒吃掉红兵
    
    # 5. 验证：即使兵被吃了，它生前点亮过的区域依然可见
    print("\n5. 验证：兵被吃后，它生前点亮过的区域是否依然可见...")
    print("\n   兵生前在 (5,4) 时点亮的区域：")
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            nr, nc = 5 + dr, 4 + dc
            if 0 <= nr < 10 and 0 <= nc < 9:
                visible = board.red_explored[nr][nc]
                status = "✅" if visible else "❌"
                print(f"   {status} ({nr},{nc}): {visible}")
    
    print("\n   兵生前在 (4,4) 时点亮的区域：")
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            nr, nc = 4 + dr, 4 + dc
            if 0 <= nr < 10 and 0 <= nc < 9:
                visible = board.red_explored[nr][nc]
                status = "✅" if visible else "❌"
                print(f"   {status} ({nr},{nc}): {visible}")
    
    # 检查关键区域
    key_positions = [(5,4), (4,4), (4,3), (4,5), (3,4)]
    all_visible = all(board.red_explored[r][c] for r, c in key_positions if 0 <= r < 10 and 0 <= c < 9)
    
    if all_visible:
        print("\n✅ 成功：即使兵被吃了，它生前点亮过的区域依然可见！")
        print("   '牺牲也要有作用' - 探索过的区域不会因为棋子被吃而消失")
        return True
    else:
        print("\n❌ 失败：兵被吃后，部分视野消失了！")
        return False

if __name__ == "__main__":
    try:
        test_simple()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

