"""
搜索模块 - 支持多种搜索引擎，可并行使用
"""
from typing import List, Dict
import requests
import config
import concurrent.futures


def search_duckduckgo(query: str, max_results: int = 10) -> List[Dict]:
    """DuckDuckGo 搜索（免费，无需 API Key）"""
    from ddgs import DDGS
    results = []
    try:
        with DDGS() as ddgs:
            search_results = ddgs.text(query, max_results=max_results)
            if search_results:
                for r in search_results:
                    results.append({
                        "title": r.get("title", ""),
                        "url": r.get("href", ""),
                        "snippet": r.get("body", ""),
                        "source": "duckduckgo"
                    })
    except Exception as e:
        print(f"DuckDuckGo 搜索错误: {e}")
    return results


def search_ollama(query: str, max_results: int = 10) -> List[Dict]:
    """Ollama Web Search"""
    results = []
    try:
        url = "https://ollama.com/api/web_search"
        headers = {
            "Authorization": f"Bearer {config.OLLAMA_API_KEY}",
            "Content-Type": "application/json"
        }
        data = {
            "query": query,
            "count": max_results
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        if isinstance(data, dict) and "results" in data:
            for r in data["results"]:
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("content", r.get("snippet", ""))[:500],
                    "source": "ollama"
                })
                
    except Exception as e:
        print(f"Ollama 搜索错误: {e}")
    
    return results


def search_minimax(query: str, max_results: int = 10, api_key: str = None) -> List[Dict]:
    """MiniMax Search"""
    results = []
    if api_key is None:
        api_key = config.MINIMAX_API_KEY
    if not api_key:
        return results
    
    try:
        url = "https://api.minimax.io/v1/coding_plan/search"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        data = {
            "query": query,
            "count": max_results
        }
        
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        if isinstance(data, dict) and "results" in data:
            for r in data["results"]:
                results.append({
                    "title": r.get("title", ""),
                    "url": r.get("url", ""),
                    "snippet": r.get("snippet", ""),
                    "source": "minimax"
                })
                
    except Exception as e:
        print(f"MiniMax 搜索错误: {e}")
    
    return results


def search_all(query: str, max_results: int = 10, engines: List[str] = None) -> List[Dict]:
    """
    并行使用多个搜索引擎，合并去重结果
    
    Args:
        query: 搜索关键词
        max_results: 每个引擎的最大结果数
        engines: 使用的引擎列表，默认 ["duckduckgo", "ollama", "minimax"]
        
    Returns:
        合并后的搜索结果列表
    """
    if engines is None:
        engines = ["duckduckgo", "ollama", "minimax"]
    
    all_results = []
    
    # 并行搜索
    with concurrent.futures.ThreadPoolExecutor() as executor:
        futures = {}
        
        if "duckduckgo" in engines:
            futures[executor.submit(search_duckduckgo, query, max_results)] = "duckduckgo"
        if "ollama" in engines:
            futures[executor.submit(search_ollama, query, max_results)] = "ollama"
        if "minimax" in engines:
            futures[executor.submit(search_minimax, query, max_results)] = "minimax"
        
        for future in concurrent.futures.as_completed(futures):
            engine = futures[future]
            try:
                results = future.result()
                print(f"  {engine}: 找到 {len(results)} 个结果")
                all_results.extend(results)
            except Exception as e:
                print(f"  {engine}: 搜索失败 - {e}")
    
    # 按 URL 去重
    seen_urls = set()
    unique_results = []
    for r in all_results:
        if r["url"] not in seen_urls:
            seen_urls.add(r["url"])
            unique_results.append(r)
    
    print(f"合并后共 {len(unique_results)} 个唯一结果")
    return unique_results


def search(query: str, max_results: int = None, engine: str = "all") -> List[Dict]:
    """
    统一搜索接口
    
    Args:
        query: 搜索关键词
        max_results: 最大结果数
        engine: 搜索引擎 ("duckduckgo", "ollama", "minimax", "all")
        
    Returns:
        搜索结果列表
    """
    if max_results is None:
        max_results = config.MAX_SEARCH_RESULTS
    
    if engine == "all":
        return search_all(query, max_results)
    elif engine == "ollama":
        return search_ollama(query, max_results)
    elif engine == "minimax":
        return search_minimax(query, max_results)
    else:
        return search_duckduckgo(query, max_results)


if __name__ == "__main__":
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("=" * 50)
    print("测试并行搜索（DuckDuckGo + Ollama + MiniMax）")
    print("=" * 50)
    
    results = search_all("Python asyncio 教程", max_results=5)
    
    print(f"\n最终结果: {len(results)} 条")
    print("-" * 50)
    
    for i, r in enumerate(results, 1):
        print(f"{i}. [{r['source']}] {r['title'][:40]}")
        print(f"   {r['url']}")
