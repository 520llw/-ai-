
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED, BLACK

def test_fog_persistence():
    print("测试迷雾永久点亮机制...")
    board = XiangqiBoard()
    board.fog_of_war = True
    
    # 1. 初始检查：第4行（楚河汉界上）应该是黑的（False）
    # 注意：红方半场是5-9行，所以第4行一开始是不可见的
    print(f"初始状态 (4,0) 可见性: {board.red_explored[4][0]}")
    if board.red_explored[4][0]:
        print("❌ 错误：初始时 (4,0) 应该是不可见的")
        return

    # 2. 移动红兵向前一步 (6,0) -> (5,0)，此时应该点亮 (4,0)
    # 因为兵在 (5,0) 时，周围3x3包括 (4,0)
    print("\n移动红兵 (6,0) -> (5,0)...")
    board.make_move(((6,0), (5,0)))
    
    # 手动触发一次视野计算（通常由前端请求触发）
    board.calculate_visibility(RED)
    
    print(f"移动后 (4,0) 可见性: {board.red_explored[4][0]}")
    if not board.red_explored[4][0]:
        print("❌ 错误：移动后 (4,0) 应该被点亮")
        return

    # 3. 兵再退回来 (5,0) -> (6,0)
    # 此时 (4,0) 不再在任何棋子的3x3范围内
    # 如果永久点亮机制生效，它应该依然是 True
    print("\n兵退回 (5,0) -> (6,0)...")
    board.make_move(((5,0), (6,0)))
    
    # 再次计算视野
    board.calculate_visibility(RED)
    
    print(f"退回后 (4,0) 可见性: {board.red_explored[4][0]}")
    if board.red_explored[4][0]:
        print("✅ 成功：迷雾没有恢复，依然可见")
    else:
        print("❌ 失败：迷雾恢复了！永久点亮机制失效")

if __name__ == "__main__":
    test_fog_persistence()

