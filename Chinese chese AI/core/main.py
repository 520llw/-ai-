import pygame
import sys
import time
# 导入我们刚才写的后端引擎
from xiangqi_engine import XiangqiBoard, XiangqiAI, RED, BLACK

# --- 1. 配置常量 (UI设置) ---
SCREEN_WIDTH = 640
SCREEN_HEIGHT = 720
GRID_SIZE = 60      # 格子大小
MARGIN_X = 50       # 棋盘左边距
MARGIN_Y = 50       # 棋盘上边距
PIECE_RADIUS = 26   # 棋子半径

# 颜色定义 (R, G, B)
COLOR_BG = (235, 205, 155)      # 木纹底色
COLOR_LINE = (0, 0, 0)          # 线条黑色
COLOR_RED = (200, 0, 0)         # 红方颜色
COLOR_BLACK = (30, 30, 30)      # 黑方颜色
COLOR_SELECT = (0, 180, 0)      # 选中框颜色 (绿色)
COLOR_VALID = (0, 200, 0, 100)  # 合法落点提示色

class ChessGameGUI:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Python 中国象棋 AI (Pygame版)")
        self.clock = pygame.time.Clock()
        
        # 字体设置 (尝试加载中文字体)
        try:
            # Windows常见中文字体: simhei (黑体), kaiti (楷体)
            self.font = pygame.font.SysFont("simhei", 32)
            self.font_small = pygame.font.SysFont("simhei", 20)
            self.font_big = pygame.font.SysFont("simhei", 60)
        except:
            print("未找到中文字体，使用默认字体")
            self.font = pygame.font.SysFont("arial", 32)

        # 核心逻辑连接
        self.board = XiangqiBoard()
        self.ai = XiangqiAI(self.board)
        
        # 游戏状态
        self.selected = None  # 当前选中的棋子 (row, col)
        self.valid_moves = [] # 当前选中的棋子能走哪里
        self.thinking = False # AI 是否正在思考

    def reset_game(self):
        """重置游戏"""
        self.board = XiangqiBoard()
        self.ai = XiangqiAI(self.board)
        self.selected = None
        self.valid_moves = []
        self.thinking = False
        print("游戏已重置")

    # --- 坐标转换工具 ---
    def grid_to_pixel(self, row, col):
        x = MARGIN_X + col * GRID_SIZE
        y = MARGIN_Y + (9 - row) * GRID_SIZE # 注意：后端row=0是底部，前端绘制需反转或通过映射
        # 修正：根据后端逻辑，row=0是黑方底线(顶部)，row=9是红方底线(底部)
        # 我们的后端代码：0行在array index 0。
        # 屏幕绘制：y 随 index 增加而增加。
        # 所以直接映射即可：
        y = MARGIN_Y + row * GRID_SIZE
        return x, y

    def pixel_to_grid(self, x, y):
        # 四舍五入找到最近的交叉点
        col = round((x - MARGIN_X) / GRID_SIZE)
        row = round((y - MARGIN_Y) / GRID_SIZE)
        if 0 <= row < 10 and 0 <= col < 9:
            return row, col
        return None

    # --- 绘制逻辑 ---
    def draw_board(self):
        self.screen.fill(COLOR_BG)
        
        # 1. 画横线 (10条)
        for i in range(10):
            start = self.grid_to_pixel(i, 0)
            end = self.grid_to_pixel(i, 8)
            pygame.draw.line(self.screen, COLOR_LINE, start, end, 1)

        # 2. 画竖线 (楚河汉界断开)
        for i in range(9):
            top_start = self.grid_to_pixel(0, i)
            top_end = self.grid_to_pixel(4, i)
            bottom_start = self.grid_to_pixel(5, i)
            bottom_end = self.grid_to_pixel(9, i)
            
            if i == 0 or i == 8:
                # 左右两条边线贯通
                pygame.draw.line(self.screen, COLOR_LINE, top_start, bottom_end, 1)
            else:
                pygame.draw.line(self.screen, COLOR_LINE, top_start, top_end, 1)
                pygame.draw.line(self.screen, COLOR_LINE, bottom_start, bottom_end, 1)

        # 3. 画九宫格斜线
        # 黑方 (顶部)
        pygame.draw.line(self.screen, COLOR_LINE, self.grid_to_pixel(0, 3), self.grid_to_pixel(2, 5), 1)
        pygame.draw.line(self.screen, COLOR_LINE, self.grid_to_pixel(0, 5), self.grid_to_pixel(2, 3), 1)
        # 红方 (底部)
        pygame.draw.line(self.screen, COLOR_LINE, self.grid_to_pixel(7, 3), self.grid_to_pixel(9, 5), 1)
        pygame.draw.line(self.screen, COLOR_LINE, self.grid_to_pixel(7, 5), self.grid_to_pixel(9, 3), 1)

        # 4. 绘制“楚河 汉界”
        text_chu = self.font.render("楚 河", True, COLOR_LINE)
        text_han = self.font.render("汉 界", True, COLOR_LINE)
        self.screen.blit(text_chu, (MARGIN_X + 1.5 * GRID_SIZE, MARGIN_Y + 4.2 * GRID_SIZE))
        self.screen.blit(text_han, (MARGIN_X + 5.5 * GRID_SIZE, MARGIN_Y + 4.2 * GRID_SIZE))

    def draw_pieces(self):
        # 汉字映射表
        char_map = {
            'r': '車', 'n': '馬', 'b': '象', 'a': '士', 'k': '将', 'c': '砲', 'p': '卒',
            'R': '車', 'N': '馬', 'B': '相', 'A': '仕', 'K': '帅', 'C': '炮', 'P': '兵'
        }

        for r in range(10):
            for c in range(9):
                piece = self.board.board[r][c]
                if piece == '.': continue

                x, y = self.grid_to_pixel(r, c)
                
                # 绘制棋子底色 (圆形)
                pygame.draw.circle(self.screen, (250, 240, 220), (x, y), PIECE_RADIUS)
                # 绘制棋子边框
                color = COLOR_RED if piece.isupper() else COLOR_BLACK
                pygame.draw.circle(self.screen, color, (x, y), PIECE_RADIUS, 2)
                
                # 绘制文字
                char = char_map.get(piece, piece)
                text = self.font.render(char, True, color)
                # 文字居中
                text_rect = text.get_rect(center=(x, y - 2)) 
                self.screen.blit(text, text_rect)

                # 绘制选中框
                if self.selected == (r, c):
                    pygame.draw.rect(self.screen, COLOR_SELECT, (x - 30, y - 30, 60, 60), 2)

    def draw_hints(self):
        # 绘制合法走法的小圆点提示
        for move in self.valid_moves:
            fr, fc = move[0]
            tr, tc = move[1]
            x, y = self.grid_to_pixel(tr, tc)
            pygame.draw.circle(self.screen, COLOR_SELECT, (x, y), 8)

    def draw_message(self):
        # 游戏结束提示
        if self.board.game_over:
            text_str = "红方胜!" if self.board.winner == RED else "黑方胜!"
            text = self.font_big.render(text_str, True, (255, 0, 0))
            # 居中显示
            text_rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2))
            # 画一个半透明背景框
            s = pygame.Surface((300, 100))
            s.set_alpha(200)
            s.fill((255, 255, 255))
            self.screen.blit(s, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 - 50))
            self.screen.blit(text, text_rect)
        elif self.thinking:
            text = self.font.render("AI 正在思考...", True, COLOR_RED)
            self.screen.blit(text, (10, 10))
        else:
            turn_text = "红方回合" if self.board.turn == RED else "黑方回合"
            color = COLOR_RED if self.board.turn == RED else COLOR_BLACK
            text = self.font_small.render(turn_text, True, color)
            self.screen.blit(text, (10, 10))

    # --- 核心交互循环 ---
    def run(self):
        running = True
        while running:
            # 1. 渲染画面
            self.draw_board()
            self.draw_pieces()
            self.draw_hints()
            self.draw_message()
            pygame.display.flip() # 刷新屏幕

            # 2. 处理 AI 回合
            if not self.board.game_over and self.board.turn == BLACK:
                # 渲染一帧显示"AI思考中"
                self.thinking = True
                self.draw_board()
                self.draw_pieces()
                self.draw_message()
                pygame.display.flip()
                
                # AI 计算
                # start_time = time.time()
                ai_move = self.ai.get_best_move(depth=3) # 深度3
                # end_time = time.time()
                
                if ai_move:
                    self.board.make_move(ai_move)
                    # 检查胜负
                    is_over, winner = self.board.check_game_status()
                else:
                    print("AI 无路可走")
                    
                self.thinking = False
                continue # 跳过这一帧的事件处理

            # 3. 处理玩家事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.KEYDOWN:
                    # 按 'c' 键重启游戏
                    if event.key == pygame.K_c:
                        self.reset_game()
                    
                elif event.type == pygame.MOUSEBUTTONDOWN and not self.board.game_over:
                    if self.board.turn == RED: # 玩家只能操作红方
                        mx, my = pygame.mouse.get_pos()
                        click_pos = self.pixel_to_grid(mx, my)
                        
                        if click_pos:
                            row, col = click_pos
                            piece = self.board.get_piece(row, col)
                            
                            # 情况A: 点击自己的棋子 (选中)
                            if self.board.get_color(piece) == RED:
                                self.selected = (row, col)
                                # 获取该棋子的所有合法走法
                                all_valid_moves = self.board.get_valid_moves()
                                # 筛选出起步点是当前选中的
                                self.valid_moves = [m for m in all_valid_moves if m[0] == (row, col)]
                                print(f"选中: {row},{col}, 棋子:{piece}")

                            # 情况B: 点击了合法落点 (移动)
                            elif self.selected:
                                target_move = (self.selected, (row, col))
                                # 检查这个移动是否在合法列表中
                                move_found = False
                                for m in self.valid_moves:
                                    if m[0] == target_move[0] and m[1] == target_move[1]:
                                        move_found = True
                                        break
                                
                                if move_found:
                                    self.board.make_move(target_move)
                                    self.selected = None
                                    self.valid_moves = []
                                    # 检查胜负
                                    self.board.check_game_status()
                                else:
                                    # 点了空地或非法位置，取消选中
                                    if piece == '.':
                                        self.selected = None
                                        self.valid_moves = []

            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = ChessGameGUI()
    game.run()