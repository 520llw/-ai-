#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 API 返回的视野数据
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_api_visibility():
    print("="*60)
    print("测试 API 视野数据")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    print("\n初始状态的视野：")
    vis = board.calculate_visibility(RED)
    
    visible_count = sum(sum(1 for v in row if v) for row in vis)
    total_count = 10 * 9
    
    print(f"可见格子数: {visible_count}/{total_count} ({visible_count*100//total_count}%)")
    
    print("\n红方半场（5-9行）：")
    for r in range(5, 10):
        row_str = ''.join('■' if vis[r][c] else '□' for c in range(9))
        print(f"第{r}行: {row_str}")
    
    print("\n黑方半场（0-4行）：")
    for r in range(0, 5):
        row_str = ''.join('■' if vis[r][c] else '□' for c in range(9))
        pieces = ''.join(board.board[r][c] if board.board[r][c] != '.' else ' ' for c in range(9))
        print(f"第{r}行: {row_str}  [{pieces}]")
    
    print("\n移动中兵一步 (6,4) -> (5,4)...")
    board.make_move(((6,4), (5,4)))
    
    vis = board.calculate_visibility(RED)
    visible_count = sum(sum(1 for v in row if v) for row in vis)
    
    print(f"\n移动后可见格子数: {visible_count}/{total_count} ({visible_count*100//total_count}%)")
    
    print("\n黑方半场（0-4行）：")
    for r in range(0, 5):
        row_str = ''.join('■' if vis[r][c] else '□' for c in range(9))
        pieces = ''.join(board.board[r][c] if board.board[r][c] != '.' else ' ' for c in range(9))
        print(f"第{r}行: {row_str}  [{pieces}]")
    
    # 统计黑方半场的可见格子
    black_half_visible = sum(sum(1 for v in vis[r] if v) for r in range(0, 5))
    print(f"\n黑方半场可见: {black_half_visible}/45 ({black_half_visible*100//45}%)")
    
    if black_half_visible > 10:
        print("⚠️  警告：黑方半场可见格子过多！")
        print("\n详细分析可见格子的来源...")
        
        # 分析每个可见格子
        for r in range(0, 5):
            for c in range(9):
                if vis[r][c]:
                    reasons = []
                    
                    # 检查是否在兵的3x3范围内
                    if abs(r - 5) <= 1 and abs(c - 4) <= 1:
                        reasons.append("兵3x3")
                    
                    # 检查是否是炮的目标
                    if (r, c) in [(2,1), (0,1), (2,7), (0,7)]:
                        reasons.append("炮视野")
                    
                    print(f"  ({r},{c}): {board.board[r][c]} - {', '.join(reasons) if reasons else '未知原因'}")
    else:
        print("✅ 黑方半场可见格子数量合理")

if __name__ == "__main__":
    test_api_visibility()

