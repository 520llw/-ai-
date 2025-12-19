#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
迷雾模式综合测试
测试各种棋子的视野规则
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_territory_vision():
    """测试领土视野：己方半场永久全亮"""
    print("\n" + "="*60)
    print("测试 1: 领土视野（己方半场永久全亮）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 红方半场（5-9行）应该全部可见
    print("检查红方半场（5-9行）是否全部可见...")
    all_visible = True
    for r in range(5, 10):
        for c in range(9):
            if not board.red_explored[r][c]:
                print(f"❌ 错误：红方半场 ({r},{c}) 不可见")
                all_visible = False
    
    if all_visible:
        print("✅ 通过：红方半场全部可见")
    
    # 黑方半场（0-4行）应该不可见
    print("\n检查黑方半场（0-4行）是否不可见...")
    all_hidden = True
    for r in range(0, 5):
        for c in range(9):
            if board.red_explored[r][c]:
                print(f"❌ 错误：黑方半场 ({r},{c}) 可见（应该不可见）")
                all_hidden = False
    
    if all_hidden:
        print("✅ 通过：黑方半场全部不可见")
    
    return all_visible and all_hidden


def test_rook_vision():
    """测试车的视野：整条直线直到被阻挡"""
    print("\n" + "="*60)
    print("测试 2: 车的视野（整条直线直到被阻挡）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 移动红车到中间位置 (6,0) -> (5,0) -> (5,4)
    print("移动红车到 (5,4)...")
    board.make_move(((9,0), (8,0)))  # 车出来
    board.make_move(((8,0), (5,0)))  # 车到河边
    board.make_move(((5,0), (5,4)))  # 车到中路
    
    # 检查车的视野：应该能看到整条直线
    print("\n检查车的横向视野（第5行）...")
    for c in range(9):
        if not board.red_explored[5][c]:
            print(f"❌ 错误：车的横向视野 (5,{c}) 不可见")
            return False
    print("✅ 通过：车的横向视野正确")
    
    print("\n检查车的纵向视野（第4列，向上直到黑方兵）...")
    # 车在 (5,4)，向上应该能看到 (4,4), (3,4)（黑方兵在这里）
    if not board.red_explored[4][4]:
        print(f"❌ 错误：车的纵向视野 (4,4) 不可见")
        return False
    if not board.red_explored[3][4]:
        print(f"❌ 错误：车的纵向视野 (3,4) 不可见（黑方兵）")
        return False
    
    # 黑方兵后面应该不可见（被阻挡）
    if board.red_explored[2][4]:
        print(f"❌ 错误：车的视野 (2,4) 可见（应该被黑方兵阻挡）")
        return False
    
    print("✅ 通过：车的纵向视野正确（被黑方兵阻挡）")
    return True


def test_knight_vision():
    """测试马的视野：能看到可以跳的点（没被蹩马脚）"""
    print("\n" + "="*60)
    print("测试 3: 马的视野（日字跳，检查蹩马脚）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 移动红马到 (7,1) -> (5,2)
    print("移动红马到 (5,2)...")
    board.make_move(((9,1), (7,2)))  # 马跳出
    board.make_move(((7,2), (5,1)))  # 马到河边
    
    # 检查马的视野：应该能看到所有可以跳的点
    print("\n检查马的视野...")
    # 马在 (5,1)，可以跳的点（没被蹩马脚）
    expected_visible = [
        (3,0), (3,2),  # 向上跳
        (7,0), (7,2),  # 向下跳（在己方半场，本来就可见）
        (4,3), (6,3)   # 向右跳
    ]
    
    for r, c in expected_visible:
        if not board.red_explored[r][c]:
            print(f"❌ 错误：马的视野 ({r},{c}) 不可见")
            return False
    
    print("✅ 通过：马的视野正确")
    return True


def test_cannon_vision():
    """测试炮的视野：能看到炮架子和打击目标，中间不可见"""
    print("\n" + "="*60)
    print("测试 4: 炮的视野（炮架子+打击目标，中间不可见）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 移动红炮到敌方半场，测试视野
    # 先移动红炮到 (4,1)（敌方半场）
    print("移动红炮到敌方半场 (4,1)...")
    board.make_move(((7,1), (5,1)))  # 炮向上
    board.make_move(((3,0), (4,0)))  # 黑方随便走
    board.make_move(((5,1), (4,1)))  # 炮继续向上
    
    # 红炮在 (4,1)，向上看：
    # (3,1) 空
    # (2,1) 黑炮 -> 炮架子
    # (1,1) 空 -> 中间区域（应该不可见）
    # (0,1) 黑马 -> 打击目标
    
    print("\n检查红炮的视野...")
    vis = board.calculate_visibility(RED)
    
    # 应该能看到炮架子（黑炮）
    if not vis[2][1]:
        print(f"❌ 错误：炮看不到炮架子 (2,1)")
        return False
    print("✅ 炮能看到炮架子 (2,1)")
    
    # 应该能看到打击目标（黑马）
    if not vis[0][1]:
        print(f"❌ 错误：炮看不到打击目标 (0,1)")
        return False
    print("✅ 炮能看到打击目标 (0,1)")
    
    # 中间区域应该不可见（注意：(3,1) 可能因为炮的3x3视野而可见，所以只检查 (1,1)）
    if vis[1][1]:
        print(f"❌ 错误：炮的中间区域 (1,1) 可见（应该不可见）")
        return False
    print("✅ 炮的中间区域 (1,1) 不可见")
    
    print("✅ 通过：炮的视野正确（炮架子+打击目标，中间不可见）")
    return True


def test_pawn_vision():
    """测试兵的视野：3x3 区域"""
    print("\n" + "="*60)
    print("测试 5: 兵的视野（3x3 区域）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 移动红兵到 (4,4)（过河）
    print("移动红兵到 (4,4)...")
    board.make_move(((6,4), (5,4)))
    board.make_move(((5,4), (4,4)))
    
    # 检查兵的 3x3 视野
    print("\n检查兵的 3x3 视野...")
    for dr in range(-1, 2):
        for dc in range(-1, 2):
            nr, nc = 4 + dr, 4 + dc
            if 0 <= nr < 10 and 0 <= nc < 9:
                if not board.red_explored[nr][nc]:
                    print(f"❌ 错误：兵的视野 ({nr},{nc}) 不可见")
                    return False
    
    print("✅ 通过：兵的 3x3 视野正确")
    return True


def test_permanent_exploration():
    """测试永久探索：点亮的区域不会恢复"""
    print("\n" + "="*60)
    print("测试 6: 永久探索（点亮的区域不会恢复）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 移动红兵前进，点亮 (4,0)
    print("红兵前进，点亮 (4,0)...")
    board.make_move(((6,0), (5,0)))
    assert board.red_explored[4][0], "兵应该点亮 (4,0)"
    
    # 兵退回
    print("红兵退回...")
    board.make_move(((5,0), (6,0)))
    
    # (4,0) 应该依然可见
    if not board.red_explored[4][0]:
        print("❌ 错误：(4,0) 的迷雾恢复了")
        return False
    
    print("✅ 通过：永久探索机制正确")
    return True


def test_enemy_invasion():
    """测试入侵暴露：敌人进入己方半场立即可见"""
    print("\n" + "="*60)
    print("测试 7: 入侵暴露（敌人进入己方半场立即可见）")
    print("="*60)
    
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 黑方马跳到红方半场
    print("黑方马跳到红方半场 (5,2)...")
    # 先让红方走一步
    board.make_move(((6,0), (5,0)))
    # 黑方马跳到 (7,2)（红方半场）
    board.make_move(((0,1), (2,2)))
    board.make_move(((5,0), (4,0)))  # 红方随便走
    board.make_move(((2,2), (4,3)))
    board.make_move(((4,0), (3,0)))  # 红方随便走
    board.make_move(((4,3), (5,1)))  # 黑马进入红方半场
    
    # 检查黑马是否可见
    vis = board.calculate_visibility(RED)
    if not vis[5][1]:
        print(f"❌ 错误：黑马在红方半场 (5,1) 不可见")
        return False
    
    print("✅ 通过：入侵暴露机制正确")
    return True


def run_all_tests():
    """运行所有测试"""
    print("\n" + "="*60)
    print("迷雾模式综合测试")
    print("="*60)
    
    tests = [
        ("领土视野", test_territory_vision),
        ("车的视野", test_rook_vision),
        ("马的视野", test_knight_vision),
        ("炮的视野", test_cannon_vision),
        ("兵的视野", test_pawn_vision),
        ("永久探索", test_permanent_exploration),
        ("入侵暴露", test_enemy_invasion)
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ 测试 '{name}' 出错: {e}")
            import traceback
            traceback.print_exc()
            results.append((name, False))
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"{status}: {name}")
    
    print(f"\n总计: {passed}/{total} 通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！迷雾模式运行正常。")
        return True
    else:
        print(f"\n⚠️  有 {total - passed} 个测试失败，请检查。")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

