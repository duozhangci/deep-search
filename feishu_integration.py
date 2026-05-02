"""
飞书深度搜索集成
接收飞书消息 → 执行搜索 → 返回结果到飞书
"""
import requests
import time
import json

# API 配置
DEEP_SEARCH_API = "http://192.168.1.164:8502"

# 飞书配置（需要填入实际的 webhook 或 API）
FEISHU_WEBHOOK = ""  # 飞书机器人 Webhook URL
FEISHU_APP_ID = ""   # 飞书应用 ID
FEISHU_APP_SECRET = ""  # 飞书应用密钥


def search_and_report(query: str, mode: str = None) -> dict:
    """
    执行搜索并返回结果
    
    Args:
        query: 搜索内容
        mode: 搜索模式（可选）
        
    Returns:
        搜索结果
    """
    # 发起搜索
    payload = {"query": query}
    if mode:
        payload["mode"] = mode
    
    response = requests.post(f"{DEEP_SEARCH_API}/search", json=payload)
    data = response.json()
    
    if data.get("error"):
        return {"error": data["error"]}
    
    task_id = data["task_id"]
    estimated_time = data.get("estimated_seconds", 60)
    
    print(f"搜索已开始，任务ID: {task_id}")
    print(f"预估时间: {int(estimated_time / 60)} 分钟")
    
    # 轮询状态
    max_wait = estimated_time * 2  # 最多等待预估时间的2倍
    waited = 0
    poll_interval = 5
    
    while waited < max_wait:
        time.sleep(poll_interval)
        waited += poll_interval
        
        status_response = requests.get(f"{DEEP_SEARCH_API}/status/{task_id}")
        status_data = status_response.json()
        
        if status_data["status"] == "completed":
            # 获取完整结果
            result_response = requests.get(f"{DEEP_SEARCH_API}/result/{task_id}")
            return result_response.json()
        
        elif status_data["status"] == "failed":
            return {"error": status_data.get("error", "搜索失败")}
        
        print(f"搜索中... ({waited}/{max_wait}秒)")
    
    return {"error": "搜索超时"}


def send_to_feishu(message: str, webhook_url: str = None):
    """
    发送消息到飞书
    
    Args:
        message: 消息内容
        webhook_url: Webhook URL（可选）
    """
    url = webhook_url or FEISHU_WEBHOOK
    if not url:
        print("未配置飞书 Webhook")
        return
    
    payload = {
        "msg_type": "text",
        "content": {
            "text": message
        }
    }
    
    response = requests.post(url, json=payload)
    return response.json()


def send_rich_message_to_feishu(title: str, content: str, webhook_url: str = None):
    """
    发送富文本消息到飞书
    """
    url = webhook_url or FEISHU_WEBHOOK
    if not url:
        print("未配置飞书 Webhook")
        return
    
    payload = {
        "msg_type": "post",
        "content": {
            "post": {
                "zh_cn": {
                    "title": title,
                    "content": [
                        [{"tag": "text", "text": content}]
                    ]
                }
            }
        }
    }
    
    response = requests.post(url, json=payload)
    return response.json()


def handle_feishu_search(query: str, mode: str = None, reply_webhook: str = None) -> str:
    """
    处理飞书搜索请求
    
    Args:
        query: 搜索内容
        mode: 搜索模式
        reply_webhook: 回复用的 Webhook
        
    Returns:
        搜索结果
    """
    # 发送开始消息
    send_to_feishu(f"🔍 开始搜索: {query}\n请稍候...", reply_webhook)
    
    # 执行搜索
    result = search_and_report(query, mode)
    
    if result.get("error"):
        send_to_feishu(f"❌ 搜索失败: {result['error']}", reply_webhook)
        return result["error"]
    
    # 提取结果
    search_result = result.get("result", {})
    final_report = search_result.get("final_report", "")
    total_pages = search_result.get("total_pages", 0)
    search_mode = search_result.get("mode", "搜索")
    
    # 构建回复消息
    reply = f"""✅ 搜索完成

📊 搜索模式: {search_mode}
📄 抓取页面: {total_pages} 个

{'='*40}
{final_report[:4000]}
{'='*40}

完整报告已生成。"""
    
    # 发送结果
    send_to_feishu(reply, reply_webhook)
    
    return reply


# Flask 服务用于接收飞书事件
from flask import Flask, request, jsonify

app = Flask(__name__)


@app.route('/feishu/webhook', methods=['POST'])
def feishu_webhook():
    """
    接收飞书消息的 Webhook
    """
    data = request.get_json()
    
    # 验证请求
    if data.get("type") == "url_verification":
        return jsonify({"challenge": data.get("challenge")})
    
    # 解析消息
    event = data.get("event", {})
    message = event.get("message", {})
    content = message.get("content", "{}")
    
    try:
        content_json = json.loads(content)
        text = content_json.get("text", "")
    except:
        text = content
    
    # 检测搜索指令
    from deep_search import detect_mode
    
    if "搜索" in text:
        mode = detect_mode(text)
        
        # 提取查询内容
        query = text
        for keyword in ["深度搜索", "全面搜索", "搜索"]:
            query = query.replace(keyword, "").strip()
        
        if query:
            # 异步处理搜索
            import threading
            thread = threading.Thread(
                target=handle_feishu_search,
                args=(query, mode, None)
            )
            thread.start()
            
            return jsonify({"status": "processing"})
    
    return jsonify({"status": "ignored"})


if __name__ == "__main__":
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("=" * 60)
    print("飞书深度搜索集成服务")
    print("=" * 60)
    print("触发词:")
    print("  搜索 XXX       → 快速搜索 (15页)")
    print("  全面搜索 XXX   → 全面搜索 (50页)")
    print("  深度搜索 XXX   → 深度搜索 (100页)")
    print("=" * 60)
    
    # 测试搜索
    text = input("\n请输入搜索指令（或直接回车启动服务）: ").strip()
    
    if text:
        from deep_search import detect_mode
        mode = detect_mode(text)
        query = text
        for keyword in ["深度搜索", "全面搜索", "搜索"]:
            query = query.replace(keyword, "").strip()
        
        print(f"\n检测到模式: {mode}")
        print(f"搜索内容: {query}\n")
        
        result = search_and_report(query, mode)
        
        if result.get("error"):
            print(f"错误: {result['error']}")
        else:
            print("\n" + "=" * 60)
            print(result.get("result", {}).get("final_report", "")[:2000])
    else:
        # 启动飞书 Webhook 服务
        print("\n启动飞书 Webhook 服务...")
        print("端点: POST /feishu/webhook")
        app.run(host='0.0.0.0', port=8503, debug=False)
