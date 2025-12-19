#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
象棋游戏 Web 服务器
"""
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import random
import sys
import os
import secrets
import time

# 添加 core 目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'core'))

from xiangqi_engine import XiangqiBoard, XiangqiAI, RED, BLACK, AI_PERSONALITIES, PIECE_VALUES
from record_manager import RecordManager

app = Flask(__name__, static_folder='assets', static_url_path='/static')
CORS(app)

# 初始化记录管理器
record_manager = RecordManager(os.path.join(os.path.dirname(__file__), 'records'))

# Game modes
class GameMode:
    PVE = 'pve'           # 人机对战
    PVP_LOCAL = 'pvp_local'  # 本地双人
    PVP_ONLINE = 'pvp_online'  # 联网对战（新）


class GameSession:
    def __init__(self, mode=GameMode.PVE, personality='master', fog_of_war=False):
        self.mode = mode
        self.personality = personality
        self.board = XiangqiBoard()
        self.board.fog_of_war = fog_of_war
        # 【迷雾模式修复】如果开启迷雾模式，确保已探索区域正确初始化
        if fog_of_war:
            self.board.reset_explored_areas()
        self.ai = XiangqiAI(self.board, personality=personality) if mode == GameMode.PVE else None

    def reset(self, personality=None, fog_of_war=False):
        if personality:
            self.personality = personality
        self.board = XiangqiBoard()
        self.board.fog_of_war = fog_of_war
        # 【迷雾模式修复】如果开启迷雾模式，确保已探索区域正确初始化
        if fog_of_war:
            self.board.reset_explored_areas()
        if self.mode == GameMode.PVE:
            self.ai = XiangqiAI(self.board, personality=self.personality)


class GameManager:
    def __init__(self):
        self.session = None

    def init_session(self, mode=GameMode.PVE, personality='master', fog_of_war=False):
        self.session = GameSession(mode=mode, personality=personality, fog_of_war=fog_of_war)
        return self.session

    def get_session(self):
        if self.session is None:
            return self.init_session()
        return self.session


game_manager = GameManager()


def get_session():
    return game_manager.get_session()


def current_board():
    return get_session().board


def current_ai():
    return get_session().ai


# ===== 联网对战：房间管理 =====
class RoomSession:
    def __init__(self, room_id, fog_of_war=True):
        self.room_id = room_id
        self.board = XiangqiBoard()
        self.board.fog_of_war = fog_of_war
        self.fog_of_war = fog_of_war
        # 玩家token：{'RED': token, 'BLACK': token}
        self.players = {}
        self.created_at = time.time()

    def visible_board_for(self, side):
        if self.board.fog_of_war:
            return self.board.get_visible_board(side)
        return self.board.board


class RoomManager:
    def __init__(self):
        self.rooms = {}

    def create_room(self, fog_of_war=True):
        room_id = secrets.token_hex(4)  # 8 hex chars
        room = RoomSession(room_id, fog_of_war=fog_of_war)
        # 默认创建者为红方
        token = secrets.token_hex(16)
        room.players[RED] = token
        self.rooms[room_id] = room
        return room, RED, token

    def join_room(self, room_id):
        room = self.rooms.get(room_id)
        if not room:
            return None, None, None
        if BLACK in room.players:
            return None, None, None  # 已满
        token = secrets.token_hex(16)
        room.players[BLACK] = token
        return room, BLACK, token

    def get_room(self, room_id):
        return self.rooms.get(room_id)


room_manager = RoomManager()


def compute_hint_move(side=RED):
    """
    仅基于可见信息给出提示走法
    - 迷雾模式下：只考虑起点/终点都在当前可见范围内的走法
    - 评分策略：优先吃子（按棋子价值），无吃子则返回第一条合法走法
    """
    session = game_manager.get_session()
    board = session.board
    valid_moves = board.get_valid_moves(side)
    if not valid_moves:
        return None

    # 迷雾过滤：只保留可见起点和终点
    if board.fog_of_war:
        visibility = board.calculate_visibility(side)
        filtered = []
        for m in valid_moves:
            (fr, fc), (tr, tc) = m
            if visibility[fr][fc] and visibility[tr][tc]:
                filtered.append(m)
        valid_moves = filtered if filtered else []

    if not valid_moves:
        return None

    # 简单评分：吃子价值优先
    best = None
    best_score = -1
    for m in valid_moves:
        (_, _), (tr, tc) = m
        target = board.board[tr][tc]
        score = PIECE_VALUES.get(target, 0)
        if score > best_score:
            best_score = score
            best = m

    # 若没有吃子，加一点随机性让提示多样
    if best is None or best_score == 0:
        best = random.choice(valid_moves)

    return best

@app.route('/')
def splash():
    return render_template('splash.html')

@app.route('/modes')
def landing():
    return render_template('landing.html')


@app.route('/replay')
def replay():
    return render_template('replay.html')


@app.route('/play')
def play():
    mode = request.args.get('mode', GameMode.PVE)
    # 只允许支持的模式
    if mode not in [GameMode.PVE, GameMode.PVP_LOCAL, GameMode.PVP_ONLINE]:
        mode = GameMode.PVE
    room_id = request.args.get('room_id')
    token = request.args.get('token')
    side = request.args.get('side')
    return render_template('index.html', initial_mode=mode, room_id=room_id, player_token=token, player_side=side)

@app.route('/api/init', methods=['POST'])
def init():
    """初始化游戏"""
    data = request.json if request.json else {}
    personality = data.get('personality', 'master')
    mode = data.get('mode', GameMode.PVE)
    fog_of_war = data.get('fog_of_war', False)
    session = game_manager.init_session(mode=mode, personality=personality, fog_of_war=fog_of_war)
    board = session.board
    return jsonify({
        'status': 'success',
        'board': board.get_visible_board(RED) if board.fog_of_war else board.board,
        'full_board': board.board if board.fog_of_war else None,
        'turn': board.turn,
        'personality': session.personality,
        'fog_of_war': board.fog_of_war,
        'mode': session.mode
    })

@app.route('/api/personalities', methods=['GET'])
def get_personalities():
    """获取所有AI个性配置"""
    personalities = {}
    for key, config in AI_PERSONALITIES.items():
        personalities[key] = {
            'name': config['name'],
            'description': config['description'],
            'depth': config['depth']
        }
    session = get_session()
    return jsonify({
        'personalities': personalities,
        'current': session.personality
    })

@app.route('/api/board', methods=['GET'])
def get_board():
    """获取当前棋盘状态"""
    board = current_board()
    return jsonify({
        'board': board.board,
        'turn': board.turn,
        'game_over': board.game_over,
        'winner': board.winner
    })

@app.route('/api/moves', methods=['GET'])
def get_moves():
    """获取所有合法走法"""
    board = current_board()
    # 检查是否游戏已结束
    if board.game_over:
        return jsonify({
            'moves': [],
            'game_over': True,
            'message': '游戏已结束'
        })
    
    valid_moves = board.get_valid_moves()
    # 转换为可序列化的格式
    moves = [[list(m[0]), list(m[1])] for m in valid_moves]
    return jsonify({
        'moves': moves,
        'turn': board.turn,
        'count': len(moves)
    })

@app.route('/api/moves/<int:row>/<int:col>', methods=['GET'])
def get_moves_for_position(row, col):
    """获取指定位置棋子的合法走法"""
    board = current_board()
    # 验证坐标范围
    if not (0 <= row < 10 and 0 <= col < 9):
        return jsonify({
            'status': 'error',
            'message': '坐标超出范围：行必须在0-9，列必须在0-8'
        }), 400
    
    # 检查位置是否有棋子
    piece = board.get_piece(row, col)
    if piece == '.' or piece is None:
        return jsonify({
            'moves': [],
            'message': '该位置没有棋子'
        })
    
    # 检查是否是当前回合的棋子
    piece_color = board.get_color(piece)
    if piece_color != board.turn:
        return jsonify({
            'moves': [],
            'message': '该棋子不是当前回合的棋子'
        })
    
    # 获取所有合法走法，筛选出从该位置出发的
    valid_moves = board.get_valid_moves()
    moves = [[list(m[0]), list(m[1])] for m in valid_moves if m[0] == (row, col)]
    
    return jsonify({
        'moves': moves,
        'piece': piece,
        'position': [row, col],
        'count': len(moves)
    })

def validate_position(pos, name="位置"):
    """验证坐标是否合法"""
    if not isinstance(pos, (list, tuple)) or len(pos) != 2:
        return False, f"{name}格式错误：必须是包含两个数字的数组"
    try:
        row, col = int(pos[0]), int(pos[1])
        if not (0 <= row < 10 and 0 <= col < 9):
            return False, f"{name}超出范围：行必须在0-9，列必须在0-8"
        return True, (row, col)
    except (ValueError, TypeError):
        return False, f"{name}格式错误：坐标必须是整数"

@app.route('/api/move', methods=['POST'])
def make_move():
    """执行一步棋"""
    board = current_board()
    session = get_session()
    # 检查游戏是否已结束
    if board.game_over:
        return jsonify({
            'status': 'error',
            'message': '游戏已结束，请重新开始'
        }), 400
    
    # 本地双人：两位玩家都可操作，只要轮到即可；人机模式仍限红方
    if session.mode == GameMode.PVE and board.turn != RED:
        return jsonify({
            'status': 'error',
            'message': '当前不是你的回合'
        }), 400
    
    # 验证请求数据
    if not request.json:
        return jsonify({'status': 'error', 'message': '请求数据为空'}), 400
    
    data = request.json
    if 'from' not in data or 'to' not in data:
        return jsonify({'status': 'error', 'message': '缺少必要参数：from 和 to'}), 400
    
    # 验证坐标格式和范围
    valid_from, result_from = validate_position(data['from'], '起始位置')
    if not valid_from:
        return jsonify({'status': 'error', 'message': result_from}), 400
    
    valid_to, result_to = validate_position(data['to'], '目标位置')
    if not valid_to:
        return jsonify({'status': 'error', 'message': result_to}), 400
    
    from_pos = result_from
    to_pos = result_to
    move = (from_pos, to_pos)
    
    # 检查起始位置是否有棋子
    piece = board.get_piece(from_pos[0], from_pos[1])
    if piece == '.' or piece is None:
        return jsonify({
            'status': 'error',
            'message': '起始位置没有棋子'
        }), 400
    
    # 检查是否是当前轮到的棋子
    piece_color = board.get_color(piece)
    if session.mode == GameMode.PVE:
        if piece_color != RED:
            return jsonify({
                'status': 'error',
                'message': '只能移动己方（红方）棋子'
            }), 400
    else:
        if piece_color != board.turn:
            return jsonify({
                'status': 'error',
                'message': '请移动当前轮到的棋子'
            }), 400
    
    # 检查是否移动到相同位置
    if from_pos == to_pos:
        return jsonify({
            'status': 'error',
            'message': '不能移动到相同位置'
        }), 400
    
    # 验证走法是否合法
    valid_moves = board.get_valid_moves()
    if move not in valid_moves:
        # 提供更详细的错误信息
        piece_name = piece
        return jsonify({
            'status': 'error',
            'message': f'非法走法：该棋子不能移动到目标位置'
        }), 400
    
    # 执行走法
    try:
        board.make_move(move)
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'执行走法时出错：{str(e)}'
        }), 500
    
    # 检查游戏状态
    is_over, winner = board.check_game_status()
    
    if is_over:
        save_game_record(board, session.mode)
    
    # 根据迷雾模式返回可见棋盘
    visible_board = board.get_visible_board(RED) if board.fog_of_war else board.board
    
    result = {
        'status': 'success',
        'board': visible_board,
        'full_board': board.board if board.fog_of_war else None,
        'turn': board.turn,
        'game_over': is_over,
        'winner': winner,
        'needs_ai_move': not is_over and board.turn == BLACK and session.mode == GameMode.PVE,
        'fog_of_war': board.fog_of_war,
        'mode': session.mode
    }
    
    # 不再在这里执行AI走法，让前端异步请求
    return jsonify(result)


@app.route('/api/ai-move', methods=['POST'])
def ai_move():
    """AI 走法（异步调用，只在人机模式下可用）"""
    session = get_session()
    board = session.board

    if session.mode != GameMode.PVE:
        return jsonify({'status': 'error', 'message': '仅人机模式可调用AI'}), 400

    if board.game_over:
        return jsonify({'status': 'error', 'message': '游戏已结束'}), 400

    if board.turn != BLACK:
        return jsonify({'status': 'error', 'message': '当前不是 AI 回合'}), 400

    try:
        personality = request.json.get('personality') if request.json else session.personality
        if personality and personality != session.personality:
            session.personality = personality
            session.ai = XiangqiAI(board, personality=personality)

        ai_instance = session.ai or XiangqiAI(board, personality=session.personality)
        session.ai = ai_instance

        ai_move_result = ai_instance.get_best_move()
        if ai_move_result:
            board.make_move(ai_move_result)
            is_over, winner = board.check_game_status()
            if is_over:
                save_game_record(board, session.mode)
            return jsonify({
                'status': 'success',
                'ai_move': {'from': list(ai_move_result[0]), 'to': list(ai_move_result[1])},
                'board': board.board,
                'turn': board.turn,
                'game_over': is_over,
                'winner': winner
            })

        is_over, winner = board.check_game_status()
        board.game_over = is_over
        board.winner = winner
        if is_over:
            save_game_record(board, session.mode)
        return jsonify({
            'status': 'success',
            'ai_move': None,
            'board': board.board,
            'turn': board.turn,
            'game_over': is_over,
            'winner': winner,
            'message': 'AI 无路可走'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'AI 计算时出错：{e}'}), 500


@app.route('/api/reset', methods=['POST'])
def reset():
    """重置游戏，保持当前模式和个性"""
    session = get_session()
    fog = session.board.fog_of_war
    session.reset(personality=session.personality, fog_of_war=fog)
    board = session.board
    return jsonify({
        'status': 'success',
        'board': board.board,
        'turn': board.turn,
        'game_over': False,
        'message': '游戏已重置',
        'mode': session.mode
    })


@app.route('/api/status', methods=['GET'])
def get_status():
    """获取游戏状态"""
    board = current_board()
    return jsonify({
        'turn': board.turn,
        'game_over': board.game_over,
        'winner': board.winner,
        'valid_moves_count': len(board.get_valid_moves()) if not board.game_over else 0,
        'history_count': len(board.history)
    })


@app.route('/api/heatmap', methods=['GET'])
def get_heatmap():
    """获取棋盘控制热力图"""
    board = current_board()
    try:
        heatmap_data = board.calculate_heatmap()
        return jsonify({
            'status': 'success',
            'heatmap': heatmap_data['control_map'],
            'red_control': heatmap_data['red_control'],
            'black_control': heatmap_data['black_control']
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'计算热力图失败：{e}'}), 500


@app.route('/api/visibility', methods=['GET'])
def get_visibility():
    """获取视野范围（迷雾模式）"""
    board = current_board()
    try:
        visibility = board.calculate_visibility(RED, board.visibility_range)
        return jsonify({
            'status': 'success',
            'visibility': visibility,
            'fog_of_war': board.fog_of_war
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'计算视野失败：{e}'}), 500


@app.route('/api/hint', methods=['GET'])
def get_hint():
    """给出提示走法（仅基于当前可见信息）"""
    board = current_board()
    if board.turn != RED:
        return jsonify({'status': 'error', 'message': '当前不是玩家回合，无法提供提示'}), 400

    hint_move = compute_hint_move(RED)
    if not hint_move:
        return jsonify({'status': 'error', 'message': '没有可用提示'}), 400

    return jsonify({
        'status': 'success',
        'hint': {
            'from': list(hint_move[0]),
            'to': list(hint_move[1])
        }
    })


@app.route('/api/undo', methods=['POST'])
def undo_move():
    """悔棋功能"""
    board = current_board()
    if not board.history:
        return jsonify({'status': 'error', 'message': '没有可悔棋的记录'}), 400

    if board.game_over:
        return jsonify({'status': 'error', 'message': '游戏已结束，无法悔棋'}), 400

    undo_count = 0
    moves_undone = []
    if board.turn == BLACK:
        if board.undo_move():
            undo_count = 1
            moves_undone.append('player')
    else:
        if board.undo_move():
            undo_count += 1
            moves_undone.append('ai')
            if board.history and board.undo_move():
                undo_count += 1
                moves_undone.append('player')

    if undo_count == 0:
        return jsonify({'status': 'error', 'message': '悔棋失败'}), 400

    return jsonify({
        'status': 'success',
        'board': board.board,
        'turn': board.turn,
        'game_over': board.game_over,
        'undo_count': undo_count,
        'moves_undone': moves_undone,
        'message': f'已撤销 {undo_count} 步'
    })


# ========== 联网对战接口 ==========
def get_room_and_side(room_id, token):
    room = room_manager.get_room(room_id)
    if not room:
        return None, None
    for side, t in room.players.items():
        if t == token:
            return room, side
    return None, None


@app.route('/api/room/create', methods=['POST'])
def room_create():
    # 强制关闭迷雾模式
    fog = False
    room, side, token = room_manager.create_room(fog_of_war=fog)
    return jsonify({
        'status': 'success',
        'room_id': room.room_id,
        'token': token,
        'side': side,
        'fog_of_war': fog
    })


@app.route('/api/room/join', methods=['POST'])
def room_join():
    data = request.json if request.json else {}
    room_id = data.get('room_id')
    if not room_id:
        return jsonify({'status': 'error', 'message': '缺少 room_id'}), 400
    room, side, token = room_manager.join_room(room_id)
    if not room:
        return jsonify({'status': 'error', 'message': '房间不存在或已满'}), 400
    return jsonify({
        'status': 'success',
        'room_id': room.room_id,
        'token': token,
        'side': side,
        'fog_of_war': room.fog_of_war
    })


@app.route('/api/room/state', methods=['GET'])
def room_state():
    room_id = request.args.get('room_id')
    token = request.args.get('token')
    room, side = get_room_and_side(room_id, token)
    if not room:
        return jsonify({'status': 'error', 'message': '房间不存在或无权限'}), 400
    board = room.board
    visible_board = board.get_visible_board(side) if board.fog_of_war else board.board
    return jsonify({
        'status': 'success',
        'room_id': room.room_id,
        'side': side,
        'board': visible_board,
        'turn': board.turn,
        'game_over': board.game_over,
        'winner': board.winner,
        'fog_of_war': board.fog_of_war,
        'player_count': len(room.players)
    })


@app.route('/api/room/move', methods=['POST'])
def room_move():
    data = request.json if request.json else {}
    room_id = data.get('room_id')
    token = data.get('token')
    room, side = get_room_and_side(room_id, token)
    if not room:
        return jsonify({'status': 'error', 'message': '房间不存在或无权限'}), 400
    
    if len(room.players) < 2:
        return jsonify({'status': 'error', 'message': '等待对手加入后才能开始'}), 400

    board = room.board

    if board.game_over:
        return jsonify({'status': 'error', 'message': '游戏已结束'}), 400
    if board.turn != side:
        return jsonify({'status': 'error', 'message': '当前不轮到你'}), 400

    if 'from' not in data or 'to' not in data:
        return jsonify({'status': 'error', 'message': '缺少必要参数：from, to'}), 400

    valid_from, result_from = validate_position(data['from'], '起始位置')
    if not valid_from:
        return jsonify({'status': 'error', 'message': result_from}), 400
    valid_to, result_to = validate_position(data['to'], '目标位置')
    if not valid_to:
        return jsonify({'status': 'error', 'message': result_to}), 400

    move = (result_from, result_to)

    piece = board.get_piece(result_from[0], result_from[1])
    if piece == '.' or piece is None:
        return jsonify({'status': 'error', 'message': '起始位置没有棋子'}), 400
    if board.get_color(piece) != side:
        return jsonify({'status': 'error', 'message': '只能移动己方棋子'}), 400

    valid_moves = board.get_valid_moves()
    if move not in valid_moves:
        return jsonify({'status': 'error', 'message': '非法走法'}), 400

    try:
        board.make_move(move)
    except Exception as e:
        return jsonify({'status': 'error', 'message': f'执行走法时出错：{e}'}), 500

    is_over, winner = board.check_game_status()
    if is_over:
        save_game_record(board, GameMode.PVP_ONLINE)
        
    visible_board = board.get_visible_board(side) if board.fog_of_war else board.board

    return jsonify({
        'status': 'success',
        'board': visible_board,
        'turn': board.turn,
        'game_over': is_over,
        'winner': winner,
        'fog_of_war': board.fog_of_war
    })

def save_game_record(board, mode):
    """保存游戏记录"""
    if not board.history:
        return
        
    serializable_moves = []
    for h in board.history:
        move = h['move']
        serializable_moves.append({
            'from': list(move[0]),
            'to': list(move[1]),
            'captured': h['captured'],
            'turn': h['turn']
        })
    
    record_manager.save_record(mode, board.winner, serializable_moves)

@app.route('/api/record/list', methods=['GET'])
def record_list():
    """获取棋谱列表"""
    records = record_manager.get_record_list()
    return jsonify({'status': 'success', 'records': records})

@app.route('/api/record/load/<record_id>', methods=['GET'])
def record_load(record_id):
    """加载棋谱详情"""
    record = record_manager.load_record(record_id)
    if not record:
        return jsonify({'status': 'error', 'message': '棋谱不存在'}), 404
    return jsonify({'status': 'success', 'record': record})

@app.route('/api/check-status', methods=['GET'])
def check_status():
    """检查当前是否被将军"""
    try:
        board = game_manager.session.board
        # 检查红方是否被将军
        red_in_check = board.is_in_check(RED)
        # 检查黑方是否被将军
        black_in_check = board.is_in_check(BLACK)
        
        if red_in_check:
            return jsonify({
                'status': 'success',
                'in_check': True,
                'side': 'RED'
            })
        elif black_in_check:
            return jsonify({
                'status': 'success',
                'in_check': True,
                'side': 'BLACK'
            })
        else:
            return jsonify({
                'status': 'success',
                'in_check': False
            })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'检查失败: {str(e)}'
        }), 500

if __name__ == '__main__':
    game_manager.init_session()
    print("=" * 50)
    print("象棋游戏 Web 服务器启动")
    print("=" * 50)
    print("访问地址: http://localhost:5000")
    print("访问地址: http://127.0.0.1:5000")
    print("按 Ctrl+C 停止服务器")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True, use_reloader=False)
