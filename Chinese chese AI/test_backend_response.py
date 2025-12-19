#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试后端返回的数据
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_initial_visible_board():
    print("="*60)
    print("测试初始状态的 get_visible_board")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 直接调用 get_visible_board
    visible = board.get_visible_board(RED)
    
    print("\n黑方半场（0-4行）的可见棋盘：")
    for r in range(0, 5):
        row_str = []
        for c in range(9):
            piece = visible[r][c]
            row_str.append(piece if piece != '.' else ' ')
        print(f"第{r}行: [{' '.join(row_str)}]")
    
    # 统计黑方半场的可见棋子
    visible_pieces = []
    for r in range(0, 5):
        for c in range(9):
            if visible[r][c] != '?' and visible[r][c] != '.':
                visible_pieces.append((r, c, visible[r][c]))
    
    print(f"\n黑方半场可见的棋子（应该只有2个炮）：")
    for r, c, piece in visible_pieces:
        print(f"  ({r},{c}): {piece}")
    
    if len(visible_pieces) == 2 and all(p[2] == 'c' for p in visible_pieces):
        print("✅ 正确：只有2个黑炮可见")
        return True
    else:
        print(f"❌ 错误：可见棋子数量 = {len(visible_pieces)}（应该是2）")
        return False

if __name__ == "__main__":
    test_initial_visible_board()

