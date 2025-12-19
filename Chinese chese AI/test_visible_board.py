#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 get_visible_board 函数
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_visible_board():
    print("="*60)
    print("测试 get_visible_board 函数")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    print("\n初始状态的可见棋盘：")
    visible = board.get_visible_board(RED)
    
    print("\n黑方半场（0-4行）：")
    for r in range(0, 5):
        row_str = []
        for c in range(9):
            piece = visible[r][c]
            if piece == '?':
                row_str.append('?')
            elif piece == '.':
                row_str.append(' ')
            else:
                row_str.append(piece)
        print(f"第{r}行: [{' '.join(row_str)}]")
    
    # 统计黑方半场的 ? 数量
    question_marks = sum(sum(1 for piece in visible[r] if piece == '?') for r in range(0, 5))
    visible_pieces = sum(sum(1 for piece in visible[r] if piece != '?' and piece != '.') for r in range(0, 5))
    
    print(f"\n黑方半场统计：")
    print(f"  迷雾格子（?）: {question_marks}")
    print(f"  可见棋子: {visible_pieces}")
    
    if question_marks < 40:
        print("❌ 错误：迷雾格子太少！")
    else:
        print("✅ 正确：大部分区域被迷雾遮挡")
    
    print("\n移动中兵一步 (6,4) -> (5,4)...")
    board.make_move(((6,4), (5,4)))
    
    visible = board.get_visible_board(RED)
    
    print("\n移动后的可见棋盘（黑方半场）：")
    for r in range(0, 5):
        row_str = []
        for c in range(9):
            piece = visible[r][c]
            if piece == '?':
                row_str.append('?')
            elif piece == '.':
                row_str.append(' ')
            else:
                row_str.append(piece)
        print(f"第{r}行: [{' '.join(row_str)}]")
    
    question_marks = sum(sum(1 for piece in visible[r] if piece == '?') for r in range(0, 5))
    visible_pieces = sum(sum(1 for piece in visible[r] if piece != '?' and piece != '.') for r in range(0, 5))
    
    print(f"\n黑方半场统计：")
    print(f"  迷雾格子（?）: {question_marks}")
    print(f"  可见棋子: {visible_pieces}")
    
    # 检查 (0,0) 的黑车是否被遮挡
    if visible[0][0] == '?':
        print(f"✅ (0,0) 黑车被迷雾遮挡")
    else:
        print(f"❌ (0,0) 黑车可见：{visible[0][0]}")
    
    # 检查 (0,4) 的黑将是否被遮挡
    if visible[0][4] == '?':
        print(f"✅ (0,4) 黑将被迷雾遮挡")
    else:
        print(f"❌ (0,4) 黑将可见：{visible[0][4]}")

if __name__ == "__main__":
    test_visible_board()

