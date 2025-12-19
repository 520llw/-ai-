#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试"牺牲也有作用"逻辑：即使棋子被吃掉，它生前点亮过的区域也应该保持点亮
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_sacrifice_effect():
    print("=" * 60)
    print("测试：牺牲也要有作用 - 棋子被吃后视野不消失")
    print("=" * 60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 1. 初始状态：第4行（楚河汉界上）应该是黑的
    print(f"\n1. 初始状态 (4,0) 可见性: {board.red_explored[4][0]}")
    assert not board.red_explored[4][0], "初始时 (4,0) 应该是不可见的"
    
    # 2. 移动红兵 (6,0) -> (5,0)
    print("\n2. 移动红兵 (6,0) -> (5,0)...")
    board.make_move(((6,0), (5,0)))
    print(f"   移动后 (4,0) 可见性: {board.red_explored[4][0]}")
    assert board.red_explored[4][0], "移动后 (4,0) 应该被点亮"
    
    # 3. 兵再前进 (5,0) -> (4,0)，此时兵在对方半场
    print("\n3. 兵前进到 (5,0) -> (4,0)（进入对方半场）...")
    board.make_move(((5,0), (4,0)))
    print(f"   兵在 (4,0) 时，周围区域应该被点亮")
    print(f"   (3,0) 可见性: {board.red_explored[3][0]}")
    print(f"   (4,1) 可见性: {board.red_explored[4][1]}")
    assert board.red_explored[3][0], "兵前进后，(3,0) 应该被点亮"
    
    # 4. 模拟黑方吃掉这个兵（兵被吃）
    print("\n4. 模拟黑方吃掉红兵（兵被吃）...")
    # 先切换回红方回合（因为刚才移动后切换到了黑方）
    board.turn = BLACK
    # 黑方吃掉红兵
    board.make_move(((3,0), (4,0)))  # 假设黑方有个棋子在 (3,0) 可以吃兵
    
    # 5. 验证：即使兵被吃了，它生前点亮过的区域依然可见
    print("\n5. 验证：兵被吃后，它生前点亮过的区域是否依然可见...")
    print(f"   (4,0) 可见性: {board.red_explored[4][0]}")
    print(f"   (3,0) 可见性: {board.red_explored[3][0]}")
    print(f"   (4,1) 可见性: {board.red_explored[4][1]}")
    
    # 这些区域应该依然可见（因为兵生前点亮过）
    if board.red_explored[4][0] and board.red_explored[3][0]:
        print("\n✅ 成功：即使兵被吃了，它生前点亮过的区域依然可见！")
        print("   '牺牲也要有作用' - 探索过的区域不会因为棋子被吃而消失")
    else:
        print("\n❌ 失败：兵被吃后，视野消失了！")
        return False
    
    print("\n" + "=" * 60)
    print("测试通过！")
    print("=" * 60)
    return True

if __name__ == "__main__":
    try:
        test_sacrifice_effect()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

