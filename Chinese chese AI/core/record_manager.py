import json
import os
import time
import secrets

class RecordManager:
    def __init__(self, storage_dir='records'):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)

    def save_record(self, mode, winner, moves, red_player='Player', black_player='AI/Player'):
        """
        保存棋谱
        """
        record_id = f"{int(time.time())}_{secrets.token_hex(4)}"
        filename = f"{record_id}.json"
        filepath = os.path.join(self.storage_dir, filename)
        
        record_data = {
            'id': record_id,
            'timestamp': int(time.time()),
            'date': time.strftime('%Y-%m-%d %H:%M:%S'),
            'mode': mode,
            'winner': winner,
            'red_player': red_player,
            'black_player': black_player,
            'moves': moves  # 假设 moves 是可以直接序列化的列表
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(record_data, f, ensure_ascii=False, indent=2)
            return record_id
        except Exception as e:
            print(f"Error saving record: {e}")
            return None

    def get_record_list(self):
        """
        获取所有棋谱列表（简略信息）
        """
        records = []
        if not os.path.exists(self.storage_dir):
            return []
            
        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                try:
                    filepath = os.path.join(self.storage_dir, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        records.append({
                            'id': data.get('id'),
                            'date': data.get('date'),
                            'mode': data.get('mode'),
                            'winner': data.get('winner'),
                            'steps': len(data.get('moves', []))
                        })
                except Exception:
                    continue
        
        # 按时间倒序排列
        records.sort(key=lambda x: x['date'], reverse=True)
        return records

    def load_record(self, record_id):
        """
        加载单个棋谱详情
        """
        filename = f"{record_id}.json"
        filepath = os.path.join(self.storage_dir, filename)
        
        if not os.path.exists(filepath):
            return None
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return None

