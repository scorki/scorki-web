import json
import os
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)
DB_FILE = "database.json"

# 初始化資料庫檔案
def load_db():
    if not os.path.exists(DB_FILE):
        initial_data = {
            "users": [],
            "orders": [],
            "posts": [
                {"title": "歡迎來到蠍瓜網", "date": "2026-06-07", "content": "這是蠍瓜網的第一篇公告，歡迎所有玩家與訪客！"}
            ],
            "services": [
                {"name": "蠍瓜伺服器客戶端工具", "note": "內含優化模組與快捷連線設定，請直接下載執行。", "url": "server.exe"}
            ],
            "products": {
                "mc-firework": [
                    {"name": "飛行 III 煙火（大包裝）", "desc": "Minecraft 內使用，鞘翅長途飛行必備！", "price": "23000 伺服幣"},
                    {"name": "飛行 III 煙火（中包裝）", "desc": "Minecraft 內使用，鞘翅飛行加速煙火", "price": "2300 伺服幣"},
                    {"name": "飛行 III 煙火（基礎包）", "desc": "Minecraft 內使用，飛行時間 III", "price": "500 伺服幣"}
                ],
                "mc-other": [],
                "shop-goods": [],
                "other-games": []
            }
        }
        save_db(initial_data)
        return initial_data
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    return render_template('index.html')

# --- API 路由 ---

@app.route('/api/data', methods=['GET'])
def get_all_data():
    return jsonify(load_db())

@app.route('/api/users', methods=['GET', 'POST'])
def handle_users():
    db = load_db()
    if request.method == 'POST':
        user = request.json
        if any(u['name'] == user['name'] for u in db['users']):
            return jsonify({"status": "error", "message": "此名稱已經被註冊過了！"}), 400
        db['users'].append(user)
        save_db(db)
        return jsonify({"status": "success"})
    return jsonify(db['users'])

@app.route('/api/products/<category>', methods=['GET', 'POST', 'PUT', 'DELETE'])
def handle_products(category):
    db = load_db()
    if request.method == 'GET':
        return jsonify(db['products'].get(category, []))
    
    data = request.json
    if category not in db['products']:
        db['products'][category] = []
        
    if request.method == 'POST':
        db['products'][category].append(data)
    elif request.method == 'PUT': # 編輯
        idx = data.get('index')
        db['products'][category][idx] = data.get('item')
    elif request.method == 'DELETE':
        idx = data.get('index')
        db['products'][category].pop(idx)
        
    save_db(db)
    return jsonify({"status": "success"})

@app.route('/api/posts', methods=['GET', 'POST', 'PUT', 'DELETE'])
def handle_posts():
    db = load_db()
    if request.method == 'GET':
        return jsonify(db['posts'])
    
    data = request.json
    if request.method == 'POST':
        db['posts'].insert(0, data)
    elif request.method == 'PUT':
        idx = data.get('index')
        db['posts'][idx] = data.get('item')
    elif request.method == 'DELETE':
        idx = data.get('index')
        db['posts'].pop(idx)
        
    save_db(db)
    return jsonify({"status": "success"})

@app.route('/api/services', methods=['GET', 'POST', 'PUT', 'DELETE'])
def handle_services():
    db = load_db()
    if request.method == 'GET':
        return jsonify(db['services'])
    
    data = request.json
    if request.method == 'POST':
        db['services'].append(data)
    elif request.method == 'PUT':
        idx = data.get('index')
        db['services'][idx] = data.get('item')
    elif request.method == 'DELETE':
        idx = data.get('index')
        db['services'].pop(idx)
        
    save_db(db)
    return jsonify({"status": "success"})

@app.route('/api/orders', methods=['GET', 'POST', 'DELETE'])
def handle_orders():
    db = load_db()
    if request.method == 'GET':
        return jsonify(db['orders'])
    
    data = request.json
    if request.method == 'POST':
        db['orders'].append(data)
    elif request.method == 'DELETE':
        idx = data.get('index')
        db['orders'].pop(idx)
        
    save_db(db)
    return jsonify({"status": "success"})

if __name__ == '__main__':
    load_db()
    # host='0.0.0.0' 允許區網內其他裝置連線，port=80 方便直接連線
    app.run(host='0.0.0.0', port=80, debug=True)