"""
深度搜索 API 服务
供 OpenClaw Agent 和飞书调用
"""
from flask import Flask, request, jsonify
from deep_search import deep_search, detect_mode, SEARCH_MODES
import threading
import uuid
import time

app = Flask(__name__)

# 任务状态存储
tasks = {}


def run_search(task_id, query, mode):
    """后台执行搜索任务"""
    try:
        tasks[task_id]["status"] = "running"
        tasks[task_id]["start_time"] = time.time()
        
        result = deep_search(query, mode=mode, silent=True)
        
        tasks[task_id]["status"] = "completed"
        tasks[task_id]["result"] = result
        tasks[task_id]["end_time"] = time.time()
        
    except Exception as e:
        tasks[task_id]["status"] = "failed"
        tasks[task_id]["error"] = str(e)


@app.route('/search', methods=['POST'])
def search():
    """
    搜索接口
    
    请求体:
    {
        "query": "搜索内容",
        "mode": "搜索/全面搜索/深度搜索" (可选，默认自动检测)
    }
    
    返回:
    {
        "task_id": "任务ID",
        "status": "pending",
        "message": "搜索已开始"
    }
    """
    data = request.get_json()
    
    if not data or not data.get('query'):
        return jsonify({"error": "缺少 query 参数"}), 400
    
    query = data['query']
    
    # 检测或使用指定模式
    if data.get('mode'):
        mode = data['mode']
    else:
        mode = detect_mode(query)
    
    # 提取查询内容
    clean_query = query
    for keyword in ["深度搜索", "全面搜索", "搜索"]:
        clean_query = clean_query.replace(keyword, "").strip()
    
    # 创建任务
    task_id = str(uuid.uuid4())[:8]
    tasks[task_id] = {
        "status": "pending",
        "query": clean_query,
        "mode": mode,
        "created_at": time.time()
    }
    
    # 后台执行
    thread = threading.Thread(target=run_search, args=(task_id, clean_query, mode))
    thread.start()
    
    # 预估时间
    cfg = SEARCH_MODES.get(mode, SEARCH_MODES["搜索"])
    estimated_time = cfg["total_pages"] * 7.5
    
    return jsonify({
        "task_id": task_id,
        "status": "pending",
        "mode": mode,
        "query": clean_query,
        "estimated_seconds": int(estimated_time),
        "message": f"搜索已开始，预计 {int(estimated_time / 60)} 分钟完成"
    })


@app.route('/status/<task_id>', methods=['GET'])
def status(task_id):
    """
    查询任务状态
    
    返回:
    {
        "task_id": "任务ID",
        "status": "pending/running/completed/failed",
        "result": {...} (如果完成)
    }
    """
    if task_id not in tasks:
        return jsonify({"error": "任务不存在"}), 404
    
    task = tasks[task_id]
    response = {
        "task_id": task_id,
        "status": task["status"],
        "query": task.get("query"),
        "mode": task.get("mode")
    }
    
    if task["status"] == "completed":
        response["result"] = {
            "mode": task["result"]["mode"],
            "total_pages": task["result"]["total_pages"],
            "iterations": task["result"]["iterations"],
            "final_report": task["result"]["final_report"]
        }
        response["elapsed_seconds"] = int(task["end_time"] - task["start_time"])
    
    elif task["status"] == "failed":
        response["error"] = task.get("error")
    
    return jsonify(response)


@app.route('/result/<task_id>', methods=['GET'])
def result(task_id):
    """
    获取完整结果
    """
    if task_id not in tasks:
        return jsonify({"error": "任务不存在"}), 404
    
    task = tasks[task_id]
    
    if task["status"] != "completed":
        return jsonify({
            "task_id": task_id,
            "status": task["status"],
            "message": "任务尚未完成"
        })
    
    return jsonify({
        "task_id": task_id,
        "status": "completed",
        "result": task["result"]
    })


@app.route('/modes', methods=['GET'])
def modes():
    """
    获取可用模式列表
    """
    return jsonify({
        "modes": {
            k: {
                "name": v["name"],
                "description": v["description"],
                "total_pages": v["total_pages"]
            }
            for k, v in SEARCH_MODES.items()
        }
    })


@app.route('/health', methods=['GET'])
def health():
    """健康检查"""
    return jsonify({"status": "ok", "service": "deep-search-api"})


if __name__ == '__main__':
    print("=" * 60)
    print("深度搜索 API 服务")
    print("=" * 60)
    print("端点:")
    print("  POST /search     - 发起搜索")
    print("  GET  /status/<id> - 查询状态")
    print("  GET  /result/<id> - 获取结果")
    print("  GET  /modes      - 获取模式列表")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=8502, debug=False)
