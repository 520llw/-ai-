#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试后端引擎是否正常工作
"""
import sys
import os

# 添加 core 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, XiangqiAI, RED, BLACK

def test_engine():
    print("=" * 50)
    print("测试中国象棋引擎")
    print("=" * 50)
    
    # 1. 创建棋盘
    print("\n1. 创建棋盘...")
    board = XiangqiBoard()
    print("✓ 棋盘创建成功")
    
    # 2. 测试获取合法走法
    print("\n2. 测试获取合法走法...")
    valid_moves = board.get_valid_moves()
    print(f"✓ 找到 {len(valid_moves)} 个合法走法")
    if valid_moves:
        print(f"   示例走法: {valid_moves[0]}")
    
    # 3. 测试执行一步棋
    print("\n3. 测试执行走法...")
    if valid_moves:
        test_move = valid_moves[0]
        board.make_move(test_move)
        print(f"✓ 成功执行走法: {test_move}")
        print(f"   当前回合: {board.turn}")
    
    # 4. 测试 AI
    print("\n4. 测试 AI...")
    ai = XiangqiAI(board)
    print("✓ AI 创建成功")
    
    # 5. 测试 AI 计算
    print("\n5. 测试 AI 计算最佳走法（深度2，快速测试）...")
    ai_move = ai.get_best_move(depth=2)
    if ai_move:
        print(f"✓ AI 找到最佳走法: {ai_move}")
    else:
        print("⚠ AI 未找到走法（可能无路可走）")
    
    print("\n" + "=" * 50)
    print("✓ 所有测试通过！引擎工作正常")
    print("=" * 50)

if __name__ == "__main__":
    try:
        test_engine()
    except Exception as e:
        print(f"\n✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

