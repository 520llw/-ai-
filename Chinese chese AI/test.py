import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, RED,
BLACK

def test_fog_persistence():
    print("测试永久点亮模式")
