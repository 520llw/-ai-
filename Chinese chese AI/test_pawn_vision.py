#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试中兵视野问题
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_center_pawn():
    print("="*60)
    print("测试中兵视野")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    print("\n初始状态：")
    print("红方半场（5-9行）应该全部可见")
    print("黑方半场（0-4行）应该不可见")
    
    # 检查初始状态
    print("\n检查黑方半场初始状态...")
    for r in range(0, 5):
        row_status = []
        for c in range(9):
            row_status.append('✓' if board.red_explored[r][c] else '✗')
        print(f"第{r}行: {' '.join(row_status)}")
    
    # 移动中兵一步 (6,4) -> (5,4)
    print("\n移动中兵一步 (6,4) -> (5,4)...")
    board.make_move(((6,4), (5,4)))
    
    # 检查移动后的视野
    print("\n移动后，检查黑方半场视野...")
    for r in range(0, 5):
        row_status = []
        for c in range(9):
            row_status.append('✓' if board.red_explored[r][c] else '✗')
        print(f"第{r}行: {' '.join(row_status)}")
    
    # 详细检查兵的 3x3 视野
    print("\n兵在 (5,4)，3x3 视野应该覆盖：")
    print("(4,3), (4,4), (4,5)")
    print("(5,3), (5,4), (5,5)")
    print("(6,3), (6,4), (6,5)")
    
    expected_visible = [
        (4,3), (4,4), (4,5),
        (5,3), (5,4), (5,5),
        (6,3), (6,4), (6,5)
    ]
    
    print("\n实际可见区域（黑方半场）：")
    visible_in_black_half = []
    for r in range(0, 5):
        for c in range(9):
            if board.red_explored[r][c]:
                visible_in_black_half.append((r, c))
    
    print(f"可见格子数: {len(visible_in_black_half)}")
    for pos in visible_in_black_half:
        print(f"  {pos}")
    
    # 检查是否有其他棋子的视野
    print("\n检查其他棋子的视野贡献...")
    
    # 红炮在 (7,1) 和 (7,7)
    print("红炮在 (7,1) 和 (7,7)，它们的视野：")
    print("  炮 (7,1) 向上看：(6,1)红兵[炮架] -> (3,1)空 -> (2,1)黑炮[目标]")
    print("  炮 (7,7) 向上看：(6,7)红兵[炮架] -> (3,7)空 -> (2,7)黑炮[目标]")
    
    # 检查炮是否看到了不该看到的
    if board.red_explored[2][1]:
        print("  ✓ 炮 (7,1) 能看到黑炮 (2,1)")
    if board.red_explored[2][7]:
        print("  ✓ 炮 (7,7) 能看到黑炮 (2,7)")
    
    # 检查中间区域
    print("\n检查不应该可见的区域...")
    should_not_see = []
    for r in range(0, 5):
        for c in range(9):
            # 排除兵的3x3视野、炮的目标
            if (r, c) not in expected_visible and (r, c) not in [(2,1), (2,7)]:
                if board.red_explored[r][c]:
                    should_not_see.append((r, c))
    
    if should_not_see:
        print(f"❌ 发现 {len(should_not_see)} 个不应该可见的格子：")
        for pos in should_not_see:
            print(f"  {pos}")
    else:
        print("✅ 没有发现不应该可见的格子")
    
    return len(should_not_see) == 0

if __name__ == "__main__":
    test_center_pawn()

