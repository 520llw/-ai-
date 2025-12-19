import copy
import random
import hashlib
from collections import defaultdict

# --- 常量定义 ---
RED = 'RED'
BLACK = 'BLACK'

# 棋子字符表示：大写红方，小写黑方
# R/r: 车, N/n: 马, B/b: 象/相, A/a: 士/仕, K/k: 帅/将, C/c: 炮, P/p: 兵/卒
PIECES = {
    'R': 'RED', 'N': 'RED', 'B': 'RED', 'A': 'RED', 'K': 'RED', 'C': 'RED', 'P': 'RED',
    'r': 'BLACK', 'n': 'BLACK', 'b': 'BLACK', 'a': 'BLACK', 'k': 'BLACK', 'c': 'BLACK', 'p': 'BLACK'
}

# 棋子价值评估（用于AI）- 更精确的价值体系
PIECE_VALUES = {
    'k': 10000, 'r': 1200, 'n': 500, 'b': 200, 'a': 200, 'c': 550, 'p': 100,
    'K': 10000, 'R': 1200, 'N': 500, 'B': 200, 'A': 200, 'C': 550, 'P': 100
}

# 残局阶段棋子价值（棋子少时的价值）
ENDGAME_PIECE_VALUES = {
    'k': 10000, 'r': 1500, 'n': 400, 'b': 150, 'a': 150, 'c': 400, 'p': 200,
    'K': 10000, 'R': 1500, 'N': 400, 'B': 150, 'A': 150, 'C': 400, 'P': 200
}

# 棋子位置表（Position Tables）- 不同阶段不同位置的价值加成
# 格式: {piece: [[row0-9], [col0-8]]} 红方视角，黑方需要翻转
POSITION_TABLES = {
    # 车的位置表 - 控制中心、底线、过河都有价值
    'R': [
        [0, 0, 0, 5, 5, 5, 0, 0, 0],  # row 0 (黑方底线)
        [0, 0, 0, 3, 3, 3, 0, 0, 0],
        [0, 0, 0, 2, 2, 2, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],  # 河界
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 1, 1, 1, 0, 0, 0],
        [0, 0, 0, 2, 2, 2, 0, 0, 0],
        [0, 0, 0, 3, 3, 3, 0, 0, 0],
        [0, 0, 0, 5, 5, 5, 0, 0, 0],  # row 9 (红方底线)
    ],
    # 马的位置表 - 中局过河后价值高
    'N': [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 2, 0, 0, 0, 2, 0, 0],
        [0, 0, 3, 0, 0, 0, 3, 0, 0],
        [0, 0, 3, 0, 0, 0, 3, 0, 0],  # 河界附近
        [0, 0, 3, 0, 0, 0, 3, 0, 0],
        [0, 0, 4, 0, 0, 0, 4, 0, 0],  # 过河后价值高
        [0, 0, 3, 0, 0, 0, 3, 0, 0],
        [0, 0, 2, 0, 0, 0, 2, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ],
    # 炮的位置表 - 中炮、底线炮价值高
    'C': [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 5, 0, 0, 0, 0],  # 中炮
        [0, 0, 0, 0, 5, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 3, 3, 3, 0, 0, 0],  # 底线炮
    ],
    # 兵的位置表 - 过河后价值大幅提升
    'P': [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],  # 河界
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [5, 5, 5, 5, 5, 5, 5, 5, 5],  # 过河后价值大幅提升
        [10, 10, 10, 10, 10, 10, 10, 10, 10],
        [15, 15, 15, 15, 15, 15, 15, 15, 15],
        [20, 20, 20, 20, 20, 20, 20, 20, 20],  # 接近底线价值最高
    ],
}

class XiangqiBoard:
    """
    中国象棋棋盘类
    
    坐标系统：
    - 行 (row): 0-9，其中 row=0 是黑方底线（棋盘顶部），row=9 是红方底线（棋盘底部）
    - 列 (col): 0-8，从左到右
    - 楚河汉界：在 row=4 和 row=5 之间
    - 黑方九宫格：row 0-2, col 3-5
    - 红方九宫格：row 7-9, col 3-5
    
    棋子表示：
    - 大写字母：红方 (R/r: 车, N/n: 马, B/b: 相/象, A/a: 仕/士, K/k: 帅/将, C/c: 炮, P/p: 兵/卒)
    - 小写字母：黑方
    """
    def __init__(self):
        self.height = 10
        self.width = 9
        self.board = self._init_board()
        self.turn = RED # 红先黑后
        self.game_over = False
        self.winner = None
        self.history = [] # 记录步数用于悔棋 (board_state, turn)
        self.fog_of_war = False  # 是否开启迷雾模式
        self.visibility_range = 3  # 视野范围（格子数，优化为3×3）
        
        # 记录已探索区域（V4.0 永久点亮规则）
        # 初始化为全False
        self.red_explored = [[False] * self.width for _ in range(self.height)]
        self.black_explored = [[False] * self.width for _ in range(self.height)]
        
        # 初始化领土视野（只有底线+九宫格默认可见）
        # 红方：底线（第9行）+ 九宫格（7-9行，3-5列）
        for c in range(9):
            self.red_explored[9][c] = True
        for r in range(7, 10):
            for c in range(3, 6):
                self.red_explored[r][c] = True
        
        # 黑方：底线（第0行）+ 九宫格（0-2行，3-5列）
        for c in range(9):
            self.black_explored[0][c] = True
        for r in range(0, 3):
            for c in range(3, 6):
                self.black_explored[r][c] = True

    def _init_board(self):
        """初始化标准棋盘"""
        return [
            ['r','n','b','a','k','a','b','n','r'], # 0: 黑方底线
            ['.','.','.','.','.','.','.','.','.'], # 1
            ['.','c','.','.','.','.','.','c','.'], # 2: 黑方炮位
            ['p','.','p','.','p','.','p','.','p'], # 3: 黑方卒位
            ['.','.','.','.','.','.','.','.','.'], # 4
            ['.','.','.','.','.','.','.','.','.'], # 5: 楚河汉界
            ['P','.','P','.','P','.','P','.','P'], # 6: 红方兵位
            ['.','C','.','.','.','.','.','C','.'], # 7: 红方炮位
            ['.','.','.','.','.','.','.','.','.'], # 8
            ['R','N','B','A','K','A','B','N','R']  # 9: 红方底线
        ]
    
    def reset_explored_areas(self):
        """重置已探索区域（迷雾模式修复）"""
        # 重置为全False
        self.red_explored = [[False] * self.width for _ in range(self.height)]
        self.black_explored = [[False] * self.width for _ in range(self.height)]
        
        # 重新初始化领土视野（只有底线+九宫格默认已探索）
        # 红方
        for c in range(9):
            self.red_explored[9][c] = True
        for r in range(7, 10):
            for c in range(3, 6):
                self.red_explored[r][c] = True
        
        # 黑方
        for c in range(9):
            self.black_explored[0][c] = True
        for r in range(0, 3):
            for c in range(3, 6):
                self.black_explored[r][c] = True

    def is_red(self, piece):
        return piece.isupper()

    def get_color(self, piece):
        if piece == '.': return None
        return RED if piece.isupper() else BLACK

    def get_piece(self, r, c):
        """
        获取指定位置的棋子
        
        Args:
            r: 行号 (0-9)
            c: 列号 (0-8)
        
        Returns:
            棋子字符，如果位置为空返回 '.'，如果坐标无效返回 None
        """
        if 0 <= r < self.height and 0 <= c < self.width:
            return self.board[r][c]
        return None
    
    def is_valid_position(self, r, c):
        """检查坐标是否在有效范围内"""
        return 0 <= r < self.height and 0 <= c < self.width

    def make_move(self, move):
        """
        执行移动（假设移动已经过验证）
        
        Args:
            move: ((from_r, from_c), (to_r, to_c)) 移动元组
        
        Returns:
            bool: 移动是否成功
        """
        (fr, fc), (tr, tc) = move
        
        # 验证坐标范围
        if not (self.is_valid_position(fr, fc) and self.is_valid_position(tr, tc)):
            raise ValueError(f"无效的坐标: from=({fr},{fc}), to=({tr},{tc})")
        
        # 【V4.0 重要修复】根据移动的棋子颜色确定移动方
        # 这样可以支持"强制移动"（测试、悔棋等场景）
        moving_piece = self.board[fr][fc]
        moving_side = self.get_color(moving_piece)
        
        captured = self.board[tr][tc]
        
        # 记录历史供悔棋
        # 注意：这里深拷贝棋盘虽然耗时，但在Python中是最安全的做法
        # 优化方案：只记录移动指令和被吃掉的子
        # 【迷雾模式修复】保存已探索区域状态，以便悔棋时恢复
        if self.fog_of_war:
            red_explored_copy = [row[:] for row in self.red_explored]
            black_explored_copy = [row[:] for row in self.black_explored]
        else:
            red_explored_copy = None
            black_explored_copy = None
        
        self.history.append({
            'move': move,
            'captured': captured,
            'turn': self.turn,
            'red_explored': red_explored_copy,
            'black_explored': black_explored_copy
        })

        # 移动棋子
        self.board[tr][tc] = self.board[fr][fc]
        self.board[fr][fc] = '.'
        
        # 【迷雾模式修复】移动后，更新视野（只调用一次，在移动完成后）
        # 这样棋子到达新位置时，周围区域立即被点亮
        # 同时，原位置的视野也会被保留（永久点亮机制）
        if self.fog_of_war:
            # 使用移动方的颜色（而不是 self.turn），支持强制移动
            self.calculate_visibility(moving_side)

        # 切换回合
        self.turn = BLACK if self.turn == RED else RED
        
        return True

    def undo_move(self):
        """悔棋"""
        if not self.history:
            return False
        
        last_state = self.history.pop()
        (fr, fc), (tr, tc) = last_state['move']
        captured = last_state['captured']
        
        # 还原棋盘
        moved_piece = self.board[tr][tc]
        self.board[fr][fc] = moved_piece
        self.board[tr][tc] = captured
        
        # 【迷雾模式修复】还原已探索区域状态
        if self.fog_of_war and 'red_explored' in last_state and last_state['red_explored'] is not None:
            self.red_explored = [row[:] for row in last_state['red_explored']]
            self.black_explored = [row[:] for row in last_state['black_explored']]
        
        # 还原回合
        self.turn = last_state['turn']
        self.game_over = False
        self.winner = None
        return True

    # ==========================
    #   核心逻辑：走法生成
    # ==========================

    def get_valid_moves(self, side=None):
        """
        获取当前回合所有的合法走法
        1. 生成伪合法走法（符合移动规则）
        2. 过滤掉会导致己方被将军的走法（送将）
        """
        if side is None:
            side = self.turn

        valid_moves = []
        pseudo_moves = self._generate_pseudo_moves(side)

        for move in pseudo_moves:
            # 模拟走一步
            (fr, fc), (tr, tc) = move
            captured = self.board[tr][tc]
            self.board[tr][tc] = self.board[fr][fc]
            self.board[fr][fc] = '.'
            
            # 迷雾模式：取消"送将"检查，允许盲走
            # 胜负条件改为直接吃掉将帅，而不是"将死"
            if self.fog_of_war:
                # 只检查老将是否照面（这个规则仍然适用）
                if not self.kings_facing():
                    valid_moves.append(move)
            else:
                # 普通模式：检查走完后，自己是否被将军，或者是否老将照面
                if not self.is_in_check(side) and not self.kings_facing():
                    valid_moves.append(move)
            
            # 撤销模拟
            self.board[fr][fc] = self.board[tr][tc]
            self.board[tr][tc] = captured

        return valid_moves

    def _generate_pseudo_moves(self, side):
        """生成符合棋子移动规则的走法（不考虑是否被将军）"""
        moves = []
        for r in range(self.height):
            for c in range(self.width):
                piece = self.board[r][c]
                if self.get_color(piece) == side:
                    # 根据棋子类型调用不同的生成函数
                    p_type = piece.lower()
                    if p_type == 'r': moves.extend(self._move_rook(r, c))
                    elif p_type == 'n': moves.extend(self._move_knight(r, c))
                    elif p_type == 'b': moves.extend(self._move_elephant(r, c))
                    elif p_type == 'a': moves.extend(self._move_advisor(r, c))
                    elif p_type == 'k': moves.extend(self._move_king(r, c))
                    elif p_type == 'c': moves.extend(self._move_cannon(r, c))
                    elif p_type == 'p': moves.extend(self._move_pawn(r, c))
        return moves

    def _is_own_piece(self, r, c, own_color):
        """检查目标位置是否是己方棋子"""
        target = self.board[r][c]
        return self.get_color(target) == own_color

    # --- 1. 车 (Rook) ---
    def _move_rook(self, r, c):
        moves = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        color = self.get_color(self.board[r][c])
        
        for dr, dc in directions:
            for i in range(1, 10):
                nr, nc = r + dr*i, c + dc*i
                if not (0 <= nr < self.height and 0 <= nc < self.width):
                    break
                
                target = self.board[nr][nc]
                if target == '.':
                    moves.append(((r, c), (nr, nc)))
                else:
                    if self.get_color(target) != color:
                        moves.append(((r, c), (nr, nc)))
                    break # 遇到棋子停止
        return moves

    # --- 2. 炮 (Cannon) ---
    def _move_cannon(self, r, c):
        moves = []
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        color = self.get_color(self.board[r][c])

        for dr, dc in directions:
            platform = False # 是否遇到炮架
            for i in range(1, 10):
                nr, nc = r + dr*i, c + dc*i
                if not (0 <= nr < self.height and 0 <= nc < self.width):
                    break
                
                target = self.board[nr][nc]
                if not platform:
                    if target == '.':
                        moves.append(((r, c), (nr, nc)))
                    else:
                        platform = True # 遇到第一个子，变成炮架
                else:
                    if target != '.':
                        if self.get_color(target) != color:
                            moves.append(((r, c), (nr, nc)))
                        break # 无论吃不吃，遇到第二个子都停止
        return moves

    # --- 3. 马 (Knight) ---
    def _move_knight(self, r, c):
        moves = []
        # (目标行, 目标列, 绊马脚行, 绊马脚列)
        jumps = [
            (r-2, c-1, r-1, c), (r-2, c+1, r-1, c),
            (r+2, c-1, r+1, c), (r+2, c+1, r+1, c),
            (r-1, c-2, r, c-1), (r+1, c-2, r, c-1),
            (r-1, c+2, r, c+1), (r+1, c+2, r, c+1)
        ]
        color = self.get_color(self.board[r][c])

        for nr, nc, br, bc in jumps:
            if 0 <= nr < self.height and 0 <= nc < self.width:
                # 蹩马脚检查
                if self.board[br][bc] == '.':
                    if not self._is_own_piece(nr, nc, color):
                        moves.append(((r, c), (nr, nc)))
        return moves

    # --- 4. 象/相 (Elephant) ---
    def _move_elephant(self, r, c):
        moves = []
        # (目标r, 目标c, 塞象眼r, 塞象眼c)
        jumps = [
            (r-2, c-2, r-1, c-1), (r-2, c+2, r-1, c+1),
            (r+2, c-2, r+1, c-1), (r+2, c+2, r+1, c+1)
        ]
        color = self.get_color(self.board[r][c])

        for nr, nc, er, ec in jumps:
            if 0 <= nr < self.height and 0 <= nc < self.width:
                # 规则：不过河
                if color == RED and nr < 5: continue
                if color == BLACK and nr > 4: continue
                
                # 塞象眼检查（需要检查边界）
                if 0 <= er < self.height and 0 <= ec < self.width:
                    if self.board[er][ec] == '.':
                        if not self._is_own_piece(nr, nc, color):
                            moves.append(((r, c), (nr, nc)))
        return moves

    # --- 5. 士/仕 (Advisor) ---
    def _move_advisor(self, r, c):
        moves = []
        offsets = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        color = self.get_color(self.board[r][c])

        for dr, dc in offsets:
            nr, nc = r + dr, c + dc
            # 九宫格限制
            if 3 <= nc <= 5:
                is_valid = False
                if color == RED and 7 <= nr <= 9: is_valid = True
                if color == BLACK and 0 <= nr <= 2: is_valid = True
                
                if is_valid and not self._is_own_piece(nr, nc, color):
                    moves.append(((r, c), (nr, nc)))
        return moves

    # --- 6. 帅/将 (King) ---
    def _move_king(self, r, c):
        moves = []
        offsets = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        color = self.get_color(self.board[r][c])

        for dr, dc in offsets:
            nr, nc = r + dr, c + dc
            if 3 <= nc <= 5:
                is_valid = False
                if color == RED and 7 <= nr <= 9: is_valid = True
                if color == BLACK and 0 <= nr <= 2: is_valid = True
                
                if is_valid and not self._is_own_piece(nr, nc, color):
                    moves.append(((r, c), (nr, nc)))
        return moves

    # --- 7. 兵/卒 (Pawn) ---
    def _move_pawn(self, r, c):
        moves = []
        color = self.get_color(self.board[r][c])
        
        # 红兵向上(-1)，黑卒向下(+1)
        dr = -1 if color == RED else 1
        
        # 前进一步
        nr, nc = r + dr, c
        if 0 <= nr < self.height and 0 <= nc < self.width:
             if not self._is_own_piece(nr, nc, color):
                 moves.append(((r, c), (nr, nc)))

        # 过河后可以横着走
        crossed_river = False
        if color == RED and r <= 4: crossed_river = True
        if color == BLACK and r >= 5: crossed_river = True
        
        if crossed_river:
            for dc in [-1, 1]:
                nr, nc = r, c + dc
                if 0 <= nc < self.width:
                    if not self._is_own_piece(nr, nc, color):
                        moves.append(((r, c), (nr, nc)))
        return moves

    # ==========================
    #   高级规则检查
    # ==========================

    def kings_facing(self):
        """
        检查是否老将照面（飞将规则）
        返回 True 如果两个老将面对面且中间无阻挡
        """
        red_k = None
        black_k = None
        
        # 找到两个老将的位置
        for r in range(0, 3):
            for c in range(3, 6):
                if self.board[r][c] == 'k': black_k = (r, c)
        for r in range(7, 10):
            for c in range(3, 6):
                if self.board[r][c] == 'K': red_k = (r, c)
                
        # 如果有一方老将被吃（理论上不可能），则不照面
        if not red_k or not black_k: return False
        
        # 必须在同一列
        if red_k[1] != black_k[1]: return False
        
        # 检查中间是否有子
        col = red_k[1]
        min_r, max_r = min(red_k[0], black_k[0]), max(red_k[0], black_k[0])
        for r in range(min_r + 1, max_r):
            if self.board[r][col] != '.':
                return False # 有子阻挡
        
        return True # 无子阻挡，照面了

    def is_in_check(self, color):
        """
        检查 color 方是否被将军
        原理：找到 King 的位置，遍历对方所有棋子，看能否攻击到 King
        """
        # 1. 找到 King
        king_pos = None
        target_char = 'K' if color == RED else 'k'
        
        # 缩小搜索范围到九宫格
        row_range = range(7, 10) if color == RED else range(0, 3)
        for r in row_range:
            for c in range(3, 6):
                if self.board[r][c] == target_char:
                    king_pos = (r, c)
                    break
            if king_pos: break
            
        if not king_pos: return True # 理论上King不该消失，但如果消失了算输
        
        # 2. 检查对方所有棋子能否吃到 King
        enemy_color = BLACK if color == RED else RED
        # 优化：不生成所有走法，只反向检查（太复杂），直接生成对方所有伪合法走法简单
        enemy_moves = self._generate_pseudo_moves(enemy_color)
        
        for move in enemy_moves:
            if move[1] == king_pos:
                return True
        return False

    def check_game_status(self):
        """
        检查游戏是否结束
        
        Returns:
            tuple: (is_over, winner)
                - is_over: 游戏是否结束
                - winner: 获胜方 ('RED' 或 'BLACK')，如果未结束则为 None
        """
        # 迷雾模式：胜负条件改为直接吃掉将帅
        if self.fog_of_war:
            # 检查红方将帅是否还在
            red_king_exists = False
            for r in range(7, 10):
                for c in range(3, 6):
                    if self.board[r][c] == 'K':
                        red_king_exists = True
                        break
                if red_king_exists:
                    break
            
            # 检查黑方将帅是否还在
            black_king_exists = False
            for r in range(0, 3):
                for c in range(3, 6):
                    if self.board[r][c] == 'k':
                        black_king_exists = True
                        break
                if black_king_exists:
                    break
            
            if not red_king_exists:
                self.game_over = True
                self.winner = BLACK
                return True, BLACK
            if not black_king_exists:
                self.game_over = True
                self.winner = RED
                return True, RED
        
        # 普通模式：检查是否已经被将死（无合法走法）
        valid_moves = self.get_valid_moves()
        if not valid_moves:
            self.game_over = True
            # 当前方无路可走，对方胜
            self.winner = BLACK if self.turn == RED else RED
            return True, self.winner
        
        # 检查是否被将死（可选：检查是否被将军且无法解除）
        # 这里可以添加更复杂的判断逻辑
        
        return False, None
    
    def get_board_string(self):
        """
        获取棋盘的字符串表示（用于调试）
        
        Returns:
            str: 棋盘的字符串表示
        """
        lines = []
        for r in range(self.height):
            line = ' '.join(self.board[r])
            lines.append(f"{r:2d}: {line}")
        return '\n'.join(lines)
    
    def calculate_visibility(self, side, visibility_range=2):
        """
        计算指定方的视野范围（V4.0 永久点亮规则）
        
        新版规则 - 永久点亮 + 领土迷雾：
        
        1. 领土视野：己方半场默认永久全亮（红方5-9行，黑方0-4行）。
        2. 永久探索：任何被己方棋子视野覆盖过的区域，永久点亮，迷雾不再恢复。
        3. 视野范围：
           - 所有棋子（包括兵）：点亮周围 3x3 区域（统一规则）。
           - 车、马、炮保留特殊攻击视野。
        
        Args:
            side: 要计算视野的一方 (RED 或 BLACK)
            visibility_range: 未使用（保留兼容性）
        
        Returns:
            list: 10x9的布尔矩阵，True表示可见，False表示不可见
        """
        # 【迷雾模式稳定性修复】确保在计算前，已探索区域状态正确
        if not self.fog_of_war:
            # 未开启迷雾模式，返回全True（全部可见）
            return [[True] * self.width for _ in range(self.height)]
        
        # 获取对应的已探索记录（V4.0 永久点亮规则）
        explored = self.red_explored if side == RED else self.black_explored
        
        # 【V5.0 新规则】领土视野优化：只有九宫格+底线永久可见
        # 其他区域需要棋子探索
        if side == RED:
            # 红方：底线（第9行）+ 九宫格（7-9行，3-5列）永久可见
            for c in range(9):
                explored[9][c] = True  # 底线
            for r in range(7, 10):
                for c in range(3, 6):
                    explored[r][c] = True  # 九宫格
        else:  # BLACK
            # 黑方：底线（第0行）+ 九宫格（0-2行，3-5列）永久可见
            for c in range(9):
                explored[0][c] = True  # 底线
            for r in range(0, 3):
                for c in range(3, 6):
                    explored[r][c] = True  # 九宫格
        
        # 遍历己方所有棋子，更新已探索区域
        for r in range(self.height):
            for c in range(self.width):
                piece = self.board[r][c]
                if piece == '.':
                    continue
                
                piece_color = self.get_color(piece)
                if piece_color != side:
                    continue
                
                # 获取棋子类型
                piece_type = piece.lower()
                
                # 1. 基础视野：根据棋子类型和位置决定视野范围
                # 车/炮：直线视野（攻击范围）
                # 马：跳跃点视野
                # 其他：周围1格（紧邻8格）
                if piece_type not in ['r', 'c', 'n']:
                    # 小子（士象兵将）：只能看到周围1格
                    for dr in range(-1, 2):
                        for dc in range(-1, 2):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.height and 0 <= nc < self.width:
                                explored[nr][nc] = True
                
                # 2. 攻击视野：根据棋子类型计算特殊视野
                
                if piece_type == 'r':  # 车：整条直线直到被阻挡
                    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
                    for dr, dc in directions:
                        for i in range(1, 10):
                            nr, nc = r + dr*i, c + dc*i
                            if not (0 <= nr < self.height and 0 <= nc < self.width):
                                break
                            explored[nr][nc] = True
                            if self.board[nr][nc] != '.':
                                break
                
                elif piece_type == 'n':  # 马：能看到可以跳的点
                    jumps = [
                        (r-2, c-1, r-1, c), (r-2, c+1, r-1, c),
                        (r+2, c-1, r+1, c), (r+2, c+1, r+1, c),
                        (r-1, c-2, r, c-1), (r+1, c-2, r, c-1),
                        (r-1, c+2, r, c+1), (r+1, c+2, r, c+1)
                    ]
                    for nr, nc, br, bc in jumps:
                        if 0 <= nr < self.height and 0 <= nc < self.width:
                            if 0 <= br < self.height and 0 <= bc < self.width:
                                if self.board[br][bc] == '.':
                                    explored[nr][nc] = True
                
                elif piece_type == 'c':  # 炮：只能用己方棋子作炮架，看到炮架后的第一个敌方棋子
                    directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
                    for dr, dc in directions:
                        platform_found = False
                        for i in range(1, 10):
                            nr, nc = r + dr*i, c + dc*i
                            if not (0 <= nr < self.height and 0 <= nc < self.width):
                                break
                            
                            target = self.board[nr][nc]
                            target_color = self.get_color(target)
                            
                            if not platform_found:
                                # 还没找到炮架子
                                if target != '.':
                                    # 遇到棋子
                                    if target_color == piece_color:
                                        # 己方棋子 -> 可以作为炮架子
                                        explored[nr][nc] = True
                                        platform_found = True
                                    else:
                                        # 敌方棋子 -> 不能作为炮架子，只能看到它（像车一样）
                                        explored[nr][nc] = True
                                        break
                            else:
                                # 已经找到己方炮架子，寻找打击目标
                                if target != '.':
                                    # 找到打击目标（敌方棋子），点亮它并停止
                                    explored[nr][nc] = True
                                    break
                                # 中间区域（炮架子和打击目标之间）不可见，不点亮
        
        # 返回已探索区域的副本（永久点亮，不会恢复）
        return [row[:] for row in explored]
    
    def get_visible_board(self, side):
        """
        获取指定方可见的棋盘状态（迷雾模式下）
        不可见的棋子显示为 '?'
        
        Args:
            side: 要获取视野的一方 (RED 或 BLACK)
        
        Returns:
            list: 10x9的棋盘，不可见位置显示为 '?'
        """
        if not self.fog_of_war:
            # 未开启迷雾模式，返回完整棋盘
            return self.board
        
        visibility = self.calculate_visibility(side, self.visibility_range)
        visible_board = []
        
        for r in range(self.height):
            row = []
            for c in range(self.width):
                if visibility[r][c]:
                    row.append(self.board[r][c])
                else:
                    # 不可见区域显示为 '?'
                    row.append('?')
            visible_board.append(row)
        
        return visible_board
    
    def calculate_heatmap(self):
        """
        计算棋盘控制热力图
        返回一个字典，包含：
        - 'control_map': 10x9的控制力矩阵（正值=红方，负值=黑方）
        - 'red_control': 10x9的红方控制力矩阵
        - 'black_control': 10x9的黑方控制力矩阵
        
        Returns:
            dict: 包含控制力数据的字典
        """
        control_map = [[0] * self.width for _ in range(self.height)]
        red_control = [[0] * self.width for _ in range(self.height)]
        black_control = [[0] * self.width for _ in range(self.height)]
        
        # 遍历棋盘上的每个棋子
        for r in range(self.height):
            for c in range(self.width):
                piece = self.board[r][c]
                if piece == '.':
                    continue
                
                piece_color = self.get_color(piece)
                p_type = piece.lower()
                
                # 获取该棋子所有能攻击到的点（伪合法走法）
                attack_moves = []
                if p_type == 'r':
                    attack_moves = self._move_rook(r, c)
                elif p_type == 'n':
                    attack_moves = self._move_knight(r, c)
                elif p_type == 'b':
                    attack_moves = self._move_elephant(r, c)
                elif p_type == 'a':
                    attack_moves = self._move_advisor(r, c)
                elif p_type == 'k':
                    attack_moves = self._move_king(r, c)
                elif p_type == 'c':
                    attack_moves = self._move_cannon(r, c)
                elif p_type == 'p':
                    attack_moves = self._move_pawn(r, c)
                
                # 根据棋子价值累加控制力
                piece_value = PIECE_VALUES.get(piece, 0)
                
                for move in attack_moves:
                    tr, tc = move[1]  # 目标位置
                    if 0 <= tr < self.height and 0 <= tc < self.width:
                        if piece_color == RED:
                            control_map[tr][tc] += piece_value
                            red_control[tr][tc] += piece_value
                        else:
                            control_map[tr][tc] -= piece_value
                            black_control[tr][tc] += piece_value
        
        return {
            'control_map': control_map,
            'red_control': red_control,
            'black_control': black_control
        }


# ==========================
#   AI 核心：Minimax + AlphaBeta
# ==========================

# AI 个性配置（终极增强版：极致差异化，个性鲜明）
AI_PERSONALITIES = {
    'rookie': {
        'name': '初出茅庐的菜鸟',
        'description': '新手级别，容易犯错，适合练习',
        'depth': 1,
        'randomness': 0.45,
        'material_weight': 2.0,
        'aggression_weight': 0.2,
        'defense_weight': 0.1,
        'coordination_weight': 0.1,
        'threat_weight': 0.3,
        'mobility_weight': 0.1,
        'quiescence_depth': 1,
        'style': 'greedy',
        'blunder_rate': 0.15,
        'sacrifice_bonus': -500,
        'king_safety': 0.3
    },
    'berserker': {
        'name': '杀气腾腾的莽夫',
        'description': '疯狂进攻，防守薄弱，压迫感强',
        'depth': 2,
        'randomness': 0.08,
        'material_weight': 0.5,
        'aggression_weight': 3.5,
        'defense_weight': 0.2,
        'coordination_weight': 1.5,
        'threat_weight': 2.0,
        'mobility_weight': 1.8,
        'quiescence_depth': 2,
        'style': 'aggressive',
        'blunder_rate': 0.0,
        'sacrifice_bonus': 300,  # 喜欢弃子进攻
        'king_safety': 0.4,  # 不太重视自己安全
        'attack_range_bonus': 50  # 棋子接近敌方底线大幅加分
    },
    'defender': {
        'name': '固若金汤的乌龟',
        'description': '防守严密，进攻缓慢，磨练残局',
        'depth': 2,
        'randomness': 0.03,
        'material_weight': 1.5,
        'aggression_weight': 0.2,
        'defense_weight': 3.5,
        'coordination_weight': 1.8,
        'threat_weight': 2.5,
        'mobility_weight': 0.3,
        'quiescence_depth': 2,
        'style': 'defensive',
        'blunder_rate': 0.0,
        'sacrifice_bonus': -800,
        'king_safety': 2.0,
        'retreat_bonus': 30
    },
    'master': {
        'name': '深不可测的大师',
        'description': '均衡强大，滴水不漏，终极挑战',
        'depth': 3,
        'randomness': 0.0,
        'material_weight': 1.5,
        'aggression_weight': 1.3,
        'defense_weight': 1.8,
        'coordination_weight': 2.0,
        'threat_weight': 3.0,
        'mobility_weight': 1.3,
        'quiescence_depth': 2,
        'style': 'balanced',
        'blunder_rate': 0.0,
        'sacrifice_bonus': 100,
        'king_safety': 2.0,
        'endgame_bonus': 150,
        'tactical_vision': 3.0,
        'control_center': 50,
        'anti_blunder': True
    }
}

class XiangqiAI:
    def __init__(self, board_obj, personality='master'):
        """
        初始化 AI
        
        Args:
            board_obj: 棋盘对象
            personality: AI 个性 ('rookie', 'berserker', 'defender', 'master')
        """
        self.board_obj = board_obj
        self.personality = personality
        self.config = AI_PERSONALITIES.get(personality, AI_PERSONALITIES['master'])
        
        # 置换表（Transposition Table）- 缓存已搜索的局面
        self.transposition_table = {}
        self.tt_hits = 0
        self.tt_misses = 0
        
        # 历史启发表（History Heuristic）- 记录走法的历史得分
        self.history_table = defaultdict(int)
        
        # 杀手走法表（Killer Moves）- 记录在相同深度导致剪枝的走法
        self.killer_moves = {}  # {depth: [move1, move2]}
        
        # 统计信息
        self.nodes_searched = 0
        self.cutoffs = 0
    
    def see(self, move):
        """
        静态交换评估（Static Exchange Evaluation）
        评估一个吃子走法的得失，避免送子
        返回：交换后的净收益（正数=有利，负数=不利）
        """
        (fr, fc), (tr, tc) = move
        attacker = self.board_obj.board[fr][fc]
        victim = self.board_obj.board[tr][tc]
        
        # 如果不是吃子，返回0
        if victim == '.' or victim == '?':
            return 0
        
        # 模拟交换序列
        attacker_color = self.board_obj.get_color(attacker)
        victim_color = self.board_obj.get_color(victim)
        
        # 如果吃的是己方棋子，大幅惩罚
        if attacker_color == victim_color:
            return -10000
        
        gain = PIECE_VALUES.get(victim, 0)
        risk = PIECE_VALUES.get(attacker, 0)
        
        # 简化SEE：检查目标位置是否被对方保护
        self.board_obj.board[tr][tc] = attacker
        self.board_obj.board[fr][fc] = '.'
        
        enemy_color = BLACK if attacker_color == RED else RED
        can_recapture = False
        
        # 检查对方是否能反吃
        enemy_moves = self.board_obj._generate_pseudo_moves(enemy_color)
        for enemy_move in enemy_moves:
            if enemy_move[1] == (tr, tc):
                can_recapture = True
                break
        
        # 恢复棋盘
        self.board_obj.board[fr][fc] = attacker
        self.board_obj.board[tr][tc] = victim
        
        if can_recapture:
            # 对方可以反吃，计算净收益
            return gain - risk
        else:
            # 对方不能反吃，纯收益
            return gain

    def evaluate(self, board, turn):
        """
        终极增强的局面评估函数（极致个性化）
        分值 = 己方子力总分 - 敌方子力总分 + 位置/战术/协调性/威胁检测/特殊战术等
        """
        material_score = 0  # 子力分数
        position_score = 0  # 位置分数
        attack_score = 0    # 进攻分数
        defense_score = 0  # 防守分数
        coordination_score = 0  # 棋子协调性分数
        threat_score = 0  # 威胁检测分数
        mobility_score = 0  # 机动性分数
        tactical_score = 0  # 战术分数（新增）
        king_safety_score = 0  # 将帅安全分数（新增）
        
        # 统计双方子力
        red_pieces = {'major': 0, 'minor': 0, 'pawns': 0}  # 大子、小子、兵
        black_pieces = {'major': 0, 'minor': 0, 'pawns': 0}
        
        # 用于威胁检测：记录每个位置被攻击/防守的次数
        red_attacks = [[0] * 9 for _ in range(10)]
        black_attacks = [[0] * 9 for _ in range(10)]
        red_defends = [[0] * 9 for _ in range(10)]
        black_defends = [[0] * 9 for _ in range(10)]
        
        for r in range(10):
            for c in range(9):
                piece = board[r][c]
                if piece == '.': continue
                
                piece_color = self.board_obj.get_color(piece)
                is_red = (piece_color == RED)
                p_type = piece.lower()
                
                # 基础子力价值（根据阶段选择）
                total_pieces = sum([red_pieces.get(k, 0) for k in red_pieces]) + sum([black_pieces.get(k, 0) for k in black_pieces])
                is_endgame = total_pieces < 15  # 棋子少于15个为残局
                
                if is_endgame:
                    base_val = ENDGAME_PIECE_VALUES.get(piece, 0)
                else:
                    base_val = PIECE_VALUES.get(piece, 0)
                
                val = base_val * self.config['material_weight']
                
                # 统计棋子类型
                if p_type in ['r', 'n', 'c']:
                    if is_red:
                        red_pieces['major'] += 1
                    else:
                        black_pieces['major'] += 1
                elif p_type in ['b', 'a']:
                    if is_red:
                        red_pieces['minor'] += 1
                    else:
                        black_pieces['minor'] += 1
                else:
                    if is_red:
                        red_pieces['pawns'] += 1
                    else:
                        black_pieces['pawns'] += 1
                
                # 位置加分（使用位置表 + 根据个性调整）
                position_bonus = 0
                
                # 使用位置表
                piece_type = piece.upper()
                if piece_type in POSITION_TABLES:
                    pos_table = POSITION_TABLES[piece_type]
                    if is_red:
                        position_bonus += pos_table[r][c]
                    else:
                        # 黑方需要翻转行
                        position_bonus += pos_table[9 - r][c]
                
                # 过河奖励（进攻型）
                if self.config['aggression_weight'] > 1.0:
                    if piece == 'P' and r < 5:  # 红兵过河
                        position_bonus += 30 * self.config['aggression_weight']
                    if piece == 'p' and r > 4:  # 黑卒过河
                        position_bonus += 30 * self.config['aggression_weight']
                
                # 中炮加分
                if piece in ['C', 'c'] and c == 4:
                    position_bonus += 15
                
                # 逼宫奖励（进攻型）
                if self.config['aggression_weight'] > 1.0:
                    if is_red and r < 6:  # 红方棋子进入对方半场
                        position_bonus += 10 * self.config['aggression_weight']
                    if not is_red and r > 3:  # 黑方棋子进入对方半场
                        position_bonus += 10 * self.config['aggression_weight']
                
                # 防守奖励（防守型）
                if self.config['defense_weight'] > 1.0:
                    # 士象全奖励
                    if piece in ['A', 'a', 'B', 'b']:
                        position_bonus += 5 * self.config['defense_weight']
                    
                    # 护驾奖励（在己方底线附近）
                    if is_red and r >= 7:
                        position_bonus += 3 * self.config['defense_weight']
                    if not is_red and r <= 2:
                        position_bonus += 3 * self.config['defense_weight']
                
                val += position_bonus
                
                # 计算该棋子的攻击范围和防守范围（用于威胁检测）
                # 注意：这里使用简化方法，避免递归调用get_valid_moves导致性能问题
                try:
                    # 获取该棋子的基本攻击范围（简化版）
                    temp_moves = self._get_piece_moves(board, r, c, piece)
                    for (tr, tc) in temp_moves:
                        if 0 <= tr < 10 and 0 <= tc < 9:  # 确保坐标有效
                            if is_red:
                                red_attacks[tr][tc] += 1
                                if board[tr][tc] != '.' and self.board_obj.get_color(board[tr][tc]) == RED:
                                    red_defends[tr][tc] += 1
                            else:
                                black_attacks[tr][tc] += 1
                                if board[tr][tc] != '.' and self.board_obj.get_color(board[tr][tc]) == BLACK:
                                    black_defends[tr][tc] += 1
                except Exception:
                    pass  # 如果计算失败，跳过（不影响主评估）
                
                # 累加分数
                if is_red:
                    material_score += base_val
                    position_score += position_bonus
                    if r < 6:
                        attack_score += 10 * self.config['aggression_weight']
                    if r >= 7:
                        defense_score += 5 * self.config['defense_weight']
                else:
                    material_score -= base_val
                    position_score -= position_bonus
                    if r > 3:
                        attack_score -= 10 * self.config['aggression_weight']
                    if r <= 2:
                        defense_score -= 5 * self.config['defense_weight']
        
        # 防守型：士象全额外奖励
        if self.config['defense_weight'] > 1.0:
            if red_pieces['minor'] >= 4:  # 红方士象全
                defense_score += 20 * self.config['defense_weight']
            if black_pieces['minor'] >= 4:  # 黑方士象全
                defense_score -= 20 * self.config['defense_weight']
        
        # 威胁检测：评估被攻击/防守的棋子
        for r in range(10):
            for c in range(9):
                piece = board[r][c]
                if piece == '.':
                    continue
                piece_color = self.board_obj.get_color(piece)
                is_red = (piece_color == RED)
                piece_val = PIECE_VALUES.get(piece, 0)
                
                if is_red:
                    # 红方棋子被黑方攻击
                    if black_attacks[r][c] > 0:
                        threat_score -= piece_val * 0.1 * black_attacks[r][c]  # 被攻击减分
                    # 红方棋子被己方防守
                    if red_defends[r][c] > 0:
                        threat_score += piece_val * 0.05 * red_defends[r][c]  # 被防守加分
                else:
                    # 黑方棋子被红方攻击
                    if red_attacks[r][c] > 0:
                        threat_score += piece_val * 0.1 * red_attacks[r][c]  # 攻击对方加分
                    # 黑方棋子被己方防守
                    if black_defends[r][c] > 0:
                        threat_score -= piece_val * 0.05 * black_defends[r][c]  # 对方防守减分
        
        # 协调性评估：车马炮配合、双车、双炮等
        if red_pieces['major'] >= 2:
            coordination_score += 15  # 大子配合
        if black_pieces['major'] >= 2:
            coordination_score -= 15
        
        # 机动性评估：根据棋子数量和类型估算（避免频繁调用get_valid_moves影响性能）
        # 大子越多，机动性通常越好
        try:
            # 简化估算：根据棋子数量和类型估算机动性
            red_mobility_est = (red_pieces['major'] * 8 + red_pieces['minor'] * 3 + red_pieces['pawns'] * 2)
            black_mobility_est = (black_pieces['major'] * 8 + black_pieces['minor'] * 3 + black_pieces['pawns'] * 2)
            mobility_score = (red_mobility_est - black_mobility_est) * 0.5
        except Exception:
            mobility_score = 0
        
        # ========== 新增：特殊战术识别 ==========
        # 1. 双车杀（两个车在同一侧，价值巨大）
        red_rooks = [(r, c) for r in range(10) for c in range(9) if board[r][c] == 'R']
        black_rooks = [(r, c) for r in range(10) for c in range(9) if board[r][c] == 'r']
        
        if len(red_rooks) == 2:
            r1, c1 = red_rooks[0]
            r2, c2 = red_rooks[1]
            # 双车在同一列或同一行
            if c1 == c2 or r1 == r2:
                tactical_score += 150 * self.config.get('tactical_vision', 1.0)
            # 双车接近敌方底线
            if r1 < 4 and r2 < 4:
                tactical_score += 100 * self.config['aggression_weight']
        
        if len(black_rooks) == 2:
            r1, c1 = black_rooks[0]
            r2, c2 = black_rooks[1]
            if c1 == c2 or r1 == r2:
                tactical_score -= 150 * self.config.get('tactical_vision', 1.0)
            if r1 > 5 and r2 > 5:
                tactical_score -= 100 * self.config['aggression_weight']
        
        # 2. 马后炮（马和炮配合）
        for r in range(10):
            for c in range(9):
                piece = board[r][c]
                if piece == 'N':  # 红方马
                    # 检查炮是否在马后
                    for dr in [-1, 1]:
                        for dc in [-1, 1]:
                            nr, nc = r + dr*2, c + dc*2
                            if 0 <= nr < 10 and 0 <= nc < 9 and board[nr][nc] == 'C':
                                tactical_score += 80 * self.config.get('tactical_vision', 1.0)
                elif piece == 'n':  # 黑方马
                    for dr in [-1, 1]:
                        for dc in [-1, 1]:
                            nr, nc = r + dr*2, c + dc*2
                            if 0 <= nr < 10 and 0 <= nc < 9 and board[nr][nc] == 'c':
                                tactical_score -= 80 * self.config.get('tactical_vision', 1.0)
        
        # 3. 将帅安全评估（新增）
        king_safety_weight = self.config.get('king_safety', 1.0)
        
        # 红方将帅安全
        for r in range(7, 10):
            for c in range(3, 6):
                if board[r][c] == 'K':
                    # 检查周围是否有保护（士象）
                    protection = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < 10 and 0 <= nc < 9:
                                if board[nr][nc] in ['A', 'B']:
                                    protection += 1
                    king_safety_score += protection * 50 * king_safety_weight
                    
                    # 检查是否被威胁（简化检查）
                    if black_attacks[r][c] > 0:
                        king_safety_score -= 300 * king_safety_weight
        
        # 黑方将帅安全
        for r in range(0, 3):
            for c in range(3, 6):
                if board[r][c] == 'k':
                    protection = 0
                    for dr in [-1, 0, 1]:
                        for dc in [-1, 0, 1]:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < 10 and 0 <= nc < 9:
                                if board[nr][nc] in ['a', 'b']:
                                    protection += 1
                    king_safety_score -= protection * 50 * king_safety_weight
                    
                    if red_attacks[r][c] > 0:
                        king_safety_score += 300 * king_safety_weight
        
        # 4. 进攻型AI特殊加分：棋子接近敌方底线
        attack_range_bonus = self.config.get('attack_range_bonus', 0)
        if attack_range_bonus > 0:
            for r in range(10):
                for c in range(9):
                    piece = board[r][c]
                    if piece != '.' and piece != '?':
                        piece_color = self.board_obj.get_color(piece)
                        if piece_color == RED and r < 3:  # 红方棋子到黑方底线
                            tactical_score += attack_range_bonus
                        elif piece_color == BLACK and r > 6:  # 黑方棋子到红方底线
                            tactical_score -= attack_range_bonus
        
        # 5. 防守型AI特殊加分：棋子留在己方半场
        retreat_bonus = self.config.get('retreat_bonus', 0)
        if retreat_bonus > 0:
            for r in range(10):
                for c in range(9):
                    piece = board[r][c]
                    if piece != '.' and piece != '?':
                        piece_color = self.board_obj.get_color(piece)
                        if piece_color == RED and r >= 6:  # 红方棋子在己方半场
                            defense_score += retreat_bonus
                        elif piece_color == BLACK and r <= 3:  # 黑方棋子在己方半场
                            defense_score -= retreat_bonus
        
        # 6. 残局特殊加分（大师AI在残局更强）
        endgame_bonus = self.config.get('endgame_bonus', 0)
        if endgame_bonus > 0 and red_pieces['major'] + black_pieces['major'] <= 4:
            # 残局阶段，兵的价值大幅提升
            pawn_count_red = red_pieces['pawns']
            pawn_count_black = black_pieces['pawns']
            tactical_score += (pawn_count_red - pawn_count_black) * endgame_bonus
        
        # 7. 中心控制加分（大师AI重视控制中心）
        control_center = self.config.get('control_center', 0)
        if control_center > 0:
            # 中心区域（3-6行，2-6列）
            for r in range(3, 7):
                for c in range(2, 7):
                    piece = board[r][c]
                    if piece != '.' and piece != '?':
                        piece_color = self.board_obj.get_color(piece)
                        if piece_color == RED:
                            tactical_score += control_center
                        else:
                            tactical_score -= control_center
        
        # 8. 将死威胁检测（大师AI能看到杀棋）
        if self.config.get('tactical_vision', 1.0) > 2.0:
            # 检查是否有将死威胁
            if self.board_obj.is_in_check(BLACK):
                tactical_score += 800  # 红方将军黑方（提高权重）
            if self.board_obj.is_in_check(RED):
                tactical_score -= 800  # 黑方将军红方（提高权重）
        
        # 9. 控制关键点位（中心、九宫要点）
        if self.config.get('tactical_vision', 1.0) > 2.0:
            # 控制九宫关键点（帅位周围）
            critical_red_points = [(7,4), (8,3), (8,4), (8,5), (9,3), (9,5)]
            critical_black_points = [(0,4), (1,3), (1,4), (1,5), (2,3), (2,5)]
            
            for r, c in critical_red_points:
                if 0 <= r < 10 and 0 <= c < 9:
                    # 红方防守这些点
                    if red_attacks[r][c] > 0:
                        defense_score += 30
                    # 黑方威胁这些点
                    if black_attacks[r][c] > 0:
                        tactical_score -= 50
            
            for r, c in critical_black_points:
                if 0 <= r < 10 and 0 <= c < 9:
                    # 黑方防守这些点
                    if black_attacks[r][c] > 0:
                        defense_score -= 30
                    # 红方威胁这些点
                    if red_attacks[r][c] > 0:
                        tactical_score += 50
        
        # 10. 送子检测（大师AI专属，极度避免送子）
        if self.config.get('anti_blunder', False):
            for r in range(10):
                for c in range(9):
                    piece = board[r][c]
                    if piece == '.' or piece == '?':
                        continue
                    piece_val = PIECE_VALUES.get(piece, 0)
                    piece_color = self.board_obj.get_color(piece)
                    
                    if piece_color == RED:
                        # 红方棋子处于危险
                        if black_attacks[r][c] > 0:
                            if black_attacks[r][c] > red_defends[r][c]:
                                # 被攻击且防守不足，这是严重的送子风险
                                threat_score -= piece_val * 0.8  # 大幅惩罚
                            elif black_attacks[r][c] == red_defends[r][c] and piece_val > 300:
                                # 大子被等量保护，也有风险
                                threat_score -= piece_val * 0.3
                    else:
                        # 黑方棋子处于危险
                        if red_attacks[r][c] > 0:
                            if red_attacks[r][c] > black_defends[r][c]:
                                threat_score += piece_val * 0.8
                            elif red_attacks[r][c] == black_defends[r][c] and piece_val > 300:
                                threat_score += piece_val * 0.3
        
        # 11. 悬挂子检测（完全没有保护的棋子）
        if self.config.get('anti_blunder', False):
            for r in range(10):
                for c in range(9):
                    piece = board[r][c]
                    if piece == '.' or piece == '?':
                        continue
                    piece_val = PIECE_VALUES.get(piece, 0)
                    piece_color = self.board_obj.get_color(piece)
                    
                    if piece_color == RED:
                        # 红方棋子完全没保护且被攻击
                        if black_attacks[r][c] > 0 and red_defends[r][c] == 0:
                            threat_score -= piece_val * 1.2  # 悬挂子严重惩罚
                    else:
                        if red_attacks[r][c] > 0 and black_defends[r][c] == 0:
                            threat_score += piece_val * 1.2
        
        # 综合评分（根据个性调整权重，使用新的个性化参数）
        coordination_weight = self.config.get('coordination_weight', 0.5)
        threat_weight = self.config.get('threat_weight', 1.2)
        mobility_weight = self.config.get('mobility_weight', 0.3)
        tactical_weight = self.config.get('tactical_vision', 1.0)
        
        total_score = (
            material_score * self.config['material_weight'] + 
            position_score + 
            attack_score * self.config['aggression_weight'] + 
            defense_score * self.config['defense_weight'] +
            coordination_score * coordination_weight +
            threat_score * threat_weight +
            mobility_score * mobility_weight +
            tactical_score * tactical_weight +
            king_safety_score
        )
        
        # 如果当前是红方视角，返回 score；如果是黑方，返回 -score
        return total_score if turn == RED else -total_score
    
    def _get_piece_moves(self, board, row, col, piece):
        """获取单个棋子在指定位置的合法走法（简化版，用于评估）"""
        moves = []
        piece_lower = piece.lower()
        
        # 简化实现：只返回基本走法，不检查合法性（用于评估）
        if piece_lower == 'r':  # 车
            # 水平方向
            for c in range(9):
                if c != col:
                    moves.append((row, c))
            # 垂直方向
            for r in range(10):
                if r != row:
                    moves.append((r, col))
        elif piece_lower == 'n':  # 马
            knight_moves = [(-2,-1), (-2,1), (-1,-2), (-1,2), (1,-2), (1,2), (2,-1), (2,1)]
            for dr, dc in knight_moves:
                nr, nc = row + dr, col + dc
                if 0 <= nr < 10 and 0 <= nc < 9:
                    moves.append((nr, nc))
        elif piece_lower == 'c':  # 炮
            # 水平方向
            for c in range(9):
                if c != col:
                    moves.append((row, c))
            # 垂直方向
            for r in range(10):
                if r != row:
                    moves.append((r, col))
        elif piece_lower == 'p':  # 兵
            if piece.isupper():  # 红兵
                if row < 5:  # 过河后可以横移
                    if col > 0:
                        moves.append((row, col-1))
                    if col < 8:
                        moves.append((row, col+1))
                if row > 0:
                    moves.append((row-1, col))
            else:  # 黑卒
                if row > 4:  # 过河后可以横移
                    if col > 0:
                        moves.append((row, col-1))
                    if col < 8:
                        moves.append((row, col+1))
                if row < 9:
                    moves.append((row+1, col))
        
        return moves

    def evaluate_complexity(self):
        """
        评估当前局面的复杂度
        返回复杂度分数（0-100），分数越高越复杂
        
        评估因素：
        1. 棋盘阶段（开局简单，残局复杂）
        2. 是否有将军威胁（有威胁需要深搜）
        3. 是否有吃子机会（有吃子需要深搜）
        4. 双方子力对比（接近需要深搜）
        5. 合法走法数量（走法多更复杂）
        """
        complexity = 0
        
        # 1. 统计棋子数量和子力
        piece_count = 0
        red_value = 0
        black_value = 0
        major_pieces = 0  # 大子数量（车、马、炮）
        
        for r in range(10):
            for c in range(9):
                piece = self.board_obj.board[r][c]
                if piece != '.':
                    piece_count += 1
                    val = PIECE_VALUES.get(piece, 0)
                    if self.board_obj.get_color(piece) == RED:
                        red_value += val
                    else:
                        black_value += val
                    # 统计大子（车、马、炮）
                    if piece.lower() in ['r', 'n', 'c']:
                        major_pieces += 1
        
        # 1. 棋盘阶段评估（0-30分）
        # 开局（棋子多，大子多）：复杂度低，走法相对固定
        # 中局（棋子中等，有吃子机会）：复杂度中等
        # 残局（棋子少，每一步关键）：复杂度高，需要深搜
        initial_pieces = 32
        piece_ratio = piece_count / initial_pieces
        
        if piece_ratio > 0.8:
            # 开局阶段（>80%棋子），复杂度低
            complexity += 10
        elif piece_ratio > 0.5:
            # 中局阶段（50%-80%棋子），复杂度中等
            complexity += 20
        elif piece_ratio > 0.3:
            # 残局前期（30%-50%棋子），复杂度较高
            complexity += 25
        else:
            # 残局后期（<30%棋子），每一步都很关键，复杂度最高
            complexity += 30
        
        # 如果大子很少，说明进入残局，需要深搜
        if major_pieces <= 4:
            complexity += 10  # 残局特征，增加复杂度
        
        # 2. 检查是否有将军威胁（0-30分）
        if self.board_obj.is_in_check(self.board_obj.turn):
            complexity += 30  # 被将军，必须深搜
        elif self.board_obj.is_in_check(BLACK if self.board_obj.turn == RED else RED):
            complexity += 20  # 对方被将军，需要深搜
        
        # 3. 检查是否有吃子机会（0-20分）
        valid_moves = self.board_obj.get_valid_moves()
        capture_moves = [m for m in valid_moves if self.board_obj.board[m[1][0]][m[1][1]] != '.']
        if capture_moves:
            # 有吃子机会，根据吃子走法比例计算
            capture_ratio = len(capture_moves) / max(len(valid_moves), 1)
            complexity += capture_ratio * 20
        
        # 4. 双方子力对比（0-15分）
        # 子力越接近，局面越复杂（势均力敌需要深搜）
        total_value = red_value + black_value
        if total_value > 0:
            value_diff = abs(red_value - black_value) / total_value
            complexity += (1 - value_diff) * 15  # 差距小，复杂度高
        
        # 5. 合法走法数量（0-5分）
        # 走法数量影响较小，主要看质量
        move_count = len(valid_moves)
        if move_count > 0:
            # 走法特别多或特别少都增加复杂度
            if move_count > 30:
                complexity += 3  # 走法很多，选择困难
            elif move_count < 5:
                complexity += 5  # 走法很少，每一步都很关键
        
        return min(complexity, 100)  # 限制在0-100之间
    
    def get_adaptive_depth(self, base_depth):
        """
        终极自适应深度调整（根据局面和AI个性）
        
        Args:
            base_depth: 基础深度（AI个性默认深度）
        
        Returns:
            int: 调整后的深度
        """
        complexity = self.evaluate_complexity()
        
        # 根据AI个性调整深度策略
        style = self.config.get('style', 'balanced')
        
        # 复杂度分级和深度调整策略：
        # 0-30: 开局阶段，简单局面
        # 30-50: 中局前期
        # 50-70: 中局后期
        # 70-100: 残局或关键决策
        
        if complexity < 30:
            # 开局阶段
            if style == 'greedy':  # 菜鸟：极度降低
                depth = max(1, base_depth - 1)
            else:  # 其他：略微降低
                depth = max(2, base_depth - 1)
        elif complexity < 50:
            # 中局前期
            if style == 'aggressive':  # 莽夫：增加深度（提前计算进攻）
                depth = base_depth + 1
            elif style == 'defensive':  # 乌龟：增加深度（提前计算防守）
                depth = base_depth + 1
            else:
                depth = base_depth
        elif complexity < 70:
            # 中局后期
            depth = base_depth
        else:
            # 残局或关键决策
            if style == 'balanced':  # 大师：适度增加深度
                depth = min(5, base_depth + 1)
            elif style == 'defensive':  # 乌龟：增加深度（残局精算）
                depth = min(5, base_depth + 1)
            else:
                depth = min(5, base_depth + 1)
        
        # 特殊情况：被将军时，适度增加深度
        if self.board_obj.is_in_check(self.board_obj.turn):
            depth = min(5, depth + 1)  # 统一限制为5层
        
        # 绝对限制：无论如何不超过5层
        depth = min(depth, 5)
        
        return depth
    
    def get_best_move(self, depth=None):
        """
        AI 入口函数（增强版：迭代深化 + 置换表 + 历史启发）
        根据个性配置和局面复杂度自适应调整搜索深度
        支持随机性选择
        """
        # 重置统计信息
        self.nodes_searched = 0
        self.cutoffs = 0
        self.tt_hits = 0
        self.tt_misses = 0
        
        # 使用配置中的深度，如果没有指定则使用配置的默认深度
        base_depth = depth if depth is not None else self.config['depth']
        
        # 根据局面复杂度自适应调整深度
        adaptive_depth = self.get_adaptive_depth(base_depth)
        
        # 获取所有合法走法
        valid_moves = self.board_obj.get_valid_moves()
        if not valid_moves:
            return None
        
        # 迭代深化：从浅到深逐步搜索（时间允许的情况下）
        best_move = None
        best_eval = -float('inf')
        move_scores = []
        
        # 只在深度>=5时使用迭代深化（优化性能）
        if adaptive_depth >= 5:
            for current_depth in range(2, adaptive_depth + 1):
                # 初始化alpha-beta窗口
                alpha = -float('inf')
                beta = float('inf')
                
                # 优化走法排序：MVV-LVA + 历史启发 + 杀手走法
                sorted_moves = self._order_moves(valid_moves, current_depth)
                
                for move in sorted_moves:
                    self.board_obj.make_move(move)
                    eval_val = -self.minimax(current_depth - 1, -float('inf'), float('inf'), is_pv=True)
                    self.board_obj.undo_move()
                    
                    move_scores.append((move, eval_val))
                    
                    if eval_val > best_eval:
                        best_eval = eval_val
                        best_move = move
                    
                    alpha = max(alpha, eval_val)
                    if alpha >= beta:
                        # 记录杀手走法
                        if current_depth not in self.killer_moves:
                            self.killer_moves[current_depth] = []
                        if move not in self.killer_moves[current_depth]:
                            self.killer_moves[current_depth].insert(0, move)
                            if len(self.killer_moves[current_depth]) > 2:
                                self.killer_moves[current_depth].pop()
                        # 更新历史表
                        self.history_table[move] += current_depth * current_depth
                        self.cutoffs += 1
                        break
        else:
            # 深度较浅，直接搜索
            alpha = -float('inf')
            beta = float('inf')
            sorted_moves = self._order_moves(valid_moves, adaptive_depth)
            
            for move in sorted_moves:
                self.board_obj.make_move(move)
                eval_val = -self.minimax(adaptive_depth - 1, -beta, -alpha, is_pv=True)
                self.board_obj.undo_move()
                
                move_scores.append((move, eval_val))
                
                if eval_val > best_eval:
                    best_eval = eval_val
                    best_move = move
                
                alpha = max(alpha, eval_val)
                if alpha >= beta:
                    self.cutoffs += 1
                    break
        
        # 如果没有走法，返回 None
        if not move_scores:
            return None
        
        # 根据随机性和臭棋率选择走法
        randomness = self.config['randomness']
        blunder_rate = self.config.get('blunder_rate', 0.0)
        
        # 新增：菜鸟AI有概率走臭棋
        if blunder_rate > 0 and random.random() < blunder_rate:
            # 故意走一步不太好的棋（模拟失误）
            move_scores.sort(key=lambda x: x[1], reverse=True)
            if len(move_scores) > 3:
                # 从中下等走法中随机选择
                blunder_choice = random.choice(move_scores[len(move_scores)//2:])
                return blunder_choice[0]
        
        if randomness > 0 and random.random() < randomness:
            # 有随机性，可能不选最优解
            # 排序走法（按分数降序）
            move_scores.sort(key=lambda x: x[1], reverse=True)
            
            # 随机选择前 N 个走法中的一个（N 取决于随机性）
            if len(move_scores) > 1:
                # 随机性越高，选择范围越大
                top_n = max(2, min(len(move_scores), int(1 + randomness * 5)))
                selected = random.choice(move_scores[:top_n])
                return selected[0]
            else:
                return move_scores[0][0]
        else:
            # 绝对理性，选择最优解
            return best_move

    def _order_moves(self, moves, depth):
        """终极优化走法排序：多种启发式结合"""
        move_scores = []
        
        for move in moves:
            score = 0
            (fr, fc), (tr, tc) = move
            
            # 1. 置换表最佳走法（最高优先级）
            board_hash = self._hash_board()
            if board_hash in self.transposition_table:
                tt_entry = self.transposition_table[board_hash]
                if tt_entry.get('move') == move:
                    score += 20000  # 最高优先级
            
            # 2. 杀手走法优先
            if depth in self.killer_moves and move in self.killer_moves[depth]:
                score += 15000
            
            # 3. 将军走法（高优先级）
            attacker = self.board_obj.board[fr][fc]
            victim = self.board_obj.board[tr][tc]
            
            # 模拟走一步看是否将军
            self.board_obj.board[tr][tc] = self.board_obj.board[fr][fc]
            self.board_obj.board[fr][fc] = '.'
            enemy_color = BLACK if self.board_obj.turn == RED else RED
            if self.board_obj.is_in_check(enemy_color):
                score += 12000  # 将军走法优先
            # 恢复棋盘
            self.board_obj.board[fr][fc] = self.board_obj.board[tr][tc]
            self.board_obj.board[tr][tc] = victim
            
            # 4. 使用SEE评估吃子走法（避免送子）
            if victim != '.' and victim != '?':
                see_score = self.see(move)
                if see_score > 0:
                    # 有利交换
                    score += see_score + 10000
                elif see_score == 0:
                    # 等价交换
                    score += 5000
                else:
                    # 不利交换（送子），大幅降低优先级
                    score += see_score - 5000
            
            # 5. 历史启发（成功的走法）
            history_score = self.history_table.get(move, 0)
            score += min(history_score, 5000)  # 限制历史分数上限
            
            # 6. 位置改进（移向更好位置）
            attacker_type = attacker.upper()
            if attacker_type in POSITION_TABLES:
                pos_table = POSITION_TABLES[attacker_type]
                is_red = self.board_obj.is_red(attacker)
                if is_red:
                    old_pos_val = pos_table[fr][fc]
                    new_pos_val = pos_table[tr][tc]
                else:
                    old_pos_val = pos_table[9-fr][fc]
                    new_pos_val = pos_table[9-tr][tc]
                score += (new_pos_val - old_pos_val) * 10
            
            # 7. 进攻性走法加分（接近敌方）
            if self.board_obj.is_red(attacker):
                if tr < fr:  # 红方向上移动（靠近黑方）
                    score += 20
            else:
                if tr > fr:  # 黑方向下移动（靠近红方）
                    score += 20
            
            # 8. 中心控制加分
            if 3 <= tr <= 6 and 3 <= tc <= 5:
                score += 30
            
            move_scores.append((move, score))
        
        # 按分数降序排序
        move_scores.sort(key=lambda x: x[1], reverse=True)
        return [m[0] for m in move_scores]

    def minimax(self, depth, alpha, beta, is_pv=False, null_move_allowed=True):
        """
        终极增强Minimax算法（Alpha-Beta + 置换表 + 安全深度限制）
        """
        self.nodes_searched += 1
        
        # 绝对深度限制（防止无限递归） - 优先检查
        MAX_DEPTH = 5
        if depth > MAX_DEPTH or depth < 0:
            return self.evaluate(self.board_obj.board, self.board_obj.turn)
        
        # 安全深度限制（防止递归过深）
        if depth <= 0:
            return self._quiescence_search(alpha, beta, 0)
        
        # 检查置换表
        board_hash = self._hash_board()
        if board_hash in self.transposition_table:
            tt_entry = self.transposition_table[board_hash]
            if tt_entry['depth'] >= depth and not is_pv:  # PV节点不使用置换表截断
                self.tt_hits += 1
                if tt_entry['flag'] == 'exact':
                    return tt_entry['eval']
                elif tt_entry['flag'] == 'lower':
                    alpha = max(alpha, tt_entry['eval'])
                elif tt_entry['flag'] == 'upper':
                    beta = min(beta, tt_entry['eval'])
                if alpha >= beta:
                    return tt_entry['eval']
        else:
            self.tt_misses += 1
        
        # 叶子节点：使用静态搜索（Quiescence Search）而不是直接评估
        if depth == 0:
            return self._quiescence_search(alpha, beta, 0)
        
        valid_moves = self.board_obj.get_valid_moves()
        if not valid_moves:
            # 无棋可走，输了，返回极小值
            return -20000 

        # 检查是否被将军（被将军时需要更深的搜索）
        in_check = self.board_obj.is_in_check(self.board_obj.turn)
        if in_check and depth > 0 and depth < MAX_DEPTH:
            depth = min(depth + 1, MAX_DEPTH - 1)  # 被将军时增加搜索深度，但严格限制最大深度

        max_eval = -float('inf')
        best_move = None
        
        # 优化走法排序
        sorted_moves = self._order_moves(valid_moves, depth)
        
        for i, move in enumerate(sorted_moves):
            self.board_obj.make_move(move)
            
            # 简化：不使用延伸，避免递归过深
            eval_val = -self.minimax(depth - 1, -beta, -alpha, is_pv=False, null_move_allowed=False)
            
            self.board_obj.undo_move()
            
            max_eval = max(max_eval, eval_val)
            if eval_val > max_eval:
                best_move = move
            
            alpha = max(alpha, eval_val)
            if alpha >= beta:
                # 记录杀手走法
                if depth not in self.killer_moves:
                    self.killer_moves[depth] = []
                if move not in self.killer_moves[depth]:
                    self.killer_moves[depth].insert(0, move)
                    if len(self.killer_moves[depth]) > 2:
                        self.killer_moves[depth].pop()
                # 更新历史表
                self.history_table[move] += depth * depth
                self.cutoffs += 1
                break  # Beta剪枝
        
        # 保存到置换表
        flag = 'exact'
        if max_eval <= alpha:
            flag = 'upper'
        elif max_eval >= beta:
            flag = 'lower'
        
        # 限制置换表大小（避免内存溢出）
        if len(self.transposition_table) < 100000:
            self.transposition_table[board_hash] = {
                'depth': depth,
                'eval': max_eval,
                'flag': flag,
                'move': best_move
            }
                
        return max_eval
    
    def _quiescence_search(self, alpha, beta, depth=0):
        """
        静态搜索（Quiescence Search）：只搜索吃子走法，直到局面稳定
        用于避免"水平线效应"（Horizon Effect）
        根据个性配置调整搜索深度
        """
        # 硬性限制静态搜索深度（防止递归过深）
        MAX_Q_DEPTH = 3
        if depth >= MAX_Q_DEPTH:
            return self.evaluate(self.board_obj.board, self.board_obj.turn)
        
        # 获取个性配置的静态搜索深度
        max_q_depth = min(self.config.get('quiescence_depth', 3), MAX_Q_DEPTH)
        if depth >= max_q_depth:
            return self.evaluate(self.board_obj.board, self.board_obj.turn)
        
        # 先评估当前局面
        stand_pat = self.evaluate(self.board_obj.board, self.board_obj.turn)
        
        if stand_pat >= beta:
            return beta
        
        if stand_pat > alpha:
            alpha = stand_pat
        
        # 只搜索吃子走法
        valid_moves = self.board_obj.get_valid_moves()
        capture_moves = [m for m in valid_moves if self.board_obj.board[m[1][0]][m[1][1]] != '.']
        
        # 如果没有吃子走法，返回当前评估值
        if not capture_moves:
            return stand_pat
        
        # 按MVV-LVA排序吃子走法
        capture_moves.sort(key=lambda m: (
            PIECE_VALUES.get(self.board_obj.board[m[1][0]][m[1][1]], 0) -
            PIECE_VALUES.get(self.board_obj.board[m[0][0]][m[0][1]], 0)
        ), reverse=True)
        
        for move in capture_moves:
            self.board_obj.make_move(move)
            eval_val = -self._quiescence_search(-beta, -alpha, depth + 1)
            self.board_obj.undo_move()
            
            if eval_val >= beta:
                return beta
            
            if eval_val > alpha:
                alpha = eval_val
        
        return alpha
    
    def _hash_board(self):
        """生成棋盘局面的哈希值（用于置换表）"""
        # 简单哈希：将棋盘转换为字符串
        board_str = ''.join(''.join(row) for row in self.board_obj.board)
        board_str += str(self.board_obj.turn)
        return hashlib.md5(board_str.encode()).hexdigest()
# ```

# ###  代码解析与使用指南

# 这段代码虽然只有一个文件，但它包含了完整的逻辑。

# #### 1. 棋盘坐标系
# * **行 (0-9)**: 第0行是黑方底线，第9行是红方底线。
# * **列 (0-8)**: 从左到右。
# * **楚河汉界**: 在索引 4 和 5 之间。

# #### 2. 核心难点实现细节
# * **蹩马脚 (`_move_knight`)**: 代码中定义了 `jumps` 列表，格式为 `(目标行, 目标列, 马脚行, 马脚列)`。循环时会先检查 `board[马脚行][马脚列]` 是否为空，只有为空时才允许跳跃。
# * **飞将规则 (`kings_facing`)**: 这是很多人容易漏掉的规则。我在 `get_valid_moves` 里做了一个特殊的检查：即使你的移动符合所有棋子走法，但如果移动后导致**老将照面**，这步棋会被视为非法并剔除。
# * **送将检查 (`is_in_check`)**: 在 `get_valid_moves` 中，我会先"模拟"走一步，然后检查自己是否被将军。如果被将军了，说明这步是"自杀"，必须剔除。

# #### 3. 如何在你的前端调用它

# 假设你在写 Pygame 的 `main.py`：

# 使用示例代码（已注释，避免在导入时执行）:
# from xiangqi_engine import XiangqiBoard, XiangqiAI, RED, BLACK
# 
# # 1. 初始化
# game = XiangqiBoard()
# ai = XiangqiAI(game)
# 
# # 2. 玩家（红方）点击移动
# # 假设玩家想把红炮从 (7, 1) 移到 (7, 4)
# move = ((7, 1), (7, 4)) 
# 
# # 3. 验证并执行
# legal_moves = game.get_valid_moves() # 获取当前所有合法走法
# if move in legal_moves:
#     game.make_move(move)
#     print("红方走了一步")
#     
#     # 4. 检查胜负
#     is_over, winner = game.check_game_status()
#     if is_over:
#         print(f"游戏结束，{winner} 获胜")
#     else:
#         # 5. AI（黑方）思考并移动
#         print("AI 思考中...")
#         ai_move = ai.get_best_move(depth=3) # 深度3大约需要1-2秒
#         if ai_move:
#             game.make_move(ai_move)
#             print(f"AI 走了: {ai_move}")