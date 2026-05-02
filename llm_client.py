"""
LLM 分析模块 - 支持 Ollama 云端和 SiliconFlow API
"""
import requests
from typing import List, Dict, Optional, Generator
import config


class LLMClient:
    """LLM 客户端基类"""
    
    def chat(self, messages: List[Dict], stream: bool = True) -> Generator[str, None, None]:
        raise NotImplementedError


class OllamaClient(LLMClient):
    """Ollama 云端客户端"""
    
    def __init__(self, model: str):
        self.model = model
        self.host = config.OLLAMA_HOST
        self.api_key = config.OLLAMA_API_KEY
    
    def chat(self, messages: List[Dict], stream: bool = True) -> Generator[str, None, None]:
        url = f"{self.host}/api/chat"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": messages,
            "stream": stream
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, stream=stream, timeout=120)
            response.raise_for_status()
            
            if stream:
                for line in response.iter_lines():
                    if line:
                        import json
                        chunk = json.loads(line)
                        if "message" in chunk and "content" in chunk["message"]:
                            yield chunk["message"]["content"]
            else:
                import json
                result = response.json()
                if "message" in result:
                    yield result["message"].get("content", "")
        except Exception as e:
            yield f"[错误] Ollama API 调用失败: {e}"


class SiliconFlowClient(LLMClient):
    """SiliconFlow API 客户端"""
    
    def __init__(self, model: str):
        self.model = model
        self.base_url = config.SILICONFLOW_BASE_URL
        self.api_key = config.SILICONFLOW_API_KEY
    
    def chat(self, messages: List[Dict], stream: bool = True) -> Generator[str, None, None]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "model": self.model,
            "messages": messages,
            "stream": stream
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, stream=stream, timeout=120)
            response.raise_for_status()
            
            if stream:
                for line in response.iter_lines():
                    if line:
                        line = line.decode('utf-8')
                        if line.startswith('data: '):
                            line = line[6:]
                        if line == '[DONE]':
                            break
                        try:
                            import json
                            chunk = json.loads(line)
                            if "choices" in chunk and len(chunk["choices"]) > 0:
                                delta = chunk["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                        except json.JSONDecodeError:
                            continue
            else:
                import json
                result = response.json()
                if "choices" in result and len(result["choices"]) > 0:
                    yield result["choices"][0]["message"].get("content", "")
        except Exception as e:
            yield f"[错误] SiliconFlow API 调用失败: {e}"


def get_client(model_key: str) -> LLMClient:
    """
    获取 LLM 客户端
    
    Args:
        model_key: 模型键名，如 "ollama-deepseek", "siliconflow-gpt54"
        
    Returns:
        LLM 客户端实例
    """
    if model_key not in config.MODELS:
        raise ValueError(f"未知的模型: {model_key}")
    
    model_config = config.MODELS[model_key]
    provider = model_config["provider"]
    model = model_config["model"]
    
    if provider == "ollama":
        return OllamaClient(model)
    elif provider == "siliconflow":
        return SiliconFlowClient(model)
    else:
        raise ValueError(f"未知的提供商: {provider}")


def analyze_content(query: str, pages: List[Dict], model_key: str = "ollama-deepseek") -> Generator[str, None, None]:
    """
    分析网页内容并生成报告
    
    Args:
        query: 用户查询
        pages: 抓取的网页内容列表
        model_key: 使用的模型
        
    Yields:
        分析结果文本流
    """
    client = get_client(model_key)
    
    # 构建上下文
    context = f"用户问题: {query}\n\n"
    context += "以下是搜索到的网页内容:\n\n"
    
    for i, page in enumerate(pages, 1):
        if page.get("content"):
            context += f"--- 网页 {i}: {page.get('title', '无标题')} ---\n"
            context += f"URL: {page['url']}\n"
            context += f"内容:\n{page['content'][:3000]}\n\n"
    
    context += "---\n\n请根据以上网页内容，回答用户的问题。要求:\n"
    context += "1. 综合分析所有相关信息\n"
    context += "2. 提取关键事实和数据\n"
    context += "3. 对比不同来源的信息\n"
    context += "4. 给出清晰的结论\n"
    context += "5. 如果信息不足，请说明\n"
    context += "6. 使用中文回答\n"
    
    messages = [{"role": "user", "content": context}]
    
    for chunk in client.chat(messages, stream=True):
        yield chunk


if __name__ == "__main__":
    # 测试
    pages = [
        {"url": "https://example.com", "title": "示例", "content": "这是一个示例内容。"}
    ]
    
    print("测试 Ollama DeepSeek...")
    for chunk in analyze_content("什么是 Python?", pages, "ollama-deepseek"):
        print(chunk, end="", flush=True)
    print("\n")
