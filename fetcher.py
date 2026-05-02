"""
网页抓取模块 - 抓取网页内容并提取文本
"""
import requests
from bs4 import BeautifulSoup
from typing import Dict, Optional
from urllib.parse import urlparse
import config
import re


def is_valid_url(url: str) -> bool:
    """检查 URL 是否有效"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False


def clean_text(text: str) -> str:
    """清理文本，去除多余空白"""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def fetch_page(url: str, timeout: int = None) -> Optional[Dict]:
    """
    抓取单个网页
    
    Args:
        url: 网页 URL
        timeout: 超时时间
        
    Returns:
        {"url": ..., "title": ..., "content": ..., "error": ...}
    """
    if timeout is None:
        timeout = config.FETCH_TIMEOUT
    
    if not is_valid_url(url):
        return {"url": url, "title": "", "content": "", "error": "无效的 URL"}
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # 检测编码
        if response.encoding.lower() in ['iso-8859-1', 'cp1252']:
            response.encoding = response.apparent_encoding or 'utf-8'
        
        soup = BeautifulSoup(response.text, 'lxml')
        
        # 移除不需要的标签
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe', 'noscript']):
            tag.decompose()
        
        # 获取标题
        title = ""
        if soup.title:
            title = soup.title.string or ""
        
        # 获取主要内容
        # 尝试找到主要内容区域
        main_content = None
        for selector in ['article', 'main', '.content', '.post', '.article', '#content', '#main']:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        if not main_content:
            main_content = soup.body
        
        if main_content:
            # 提取段落文本
            paragraphs = main_content.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li'])
            content = "\n".join([clean_text(p.get_text()) for p in paragraphs if p.get_text().strip()])
        else:
            content = clean_text(soup.get_text())
        
        # 限制内容长度
        if len(content) > 10000:
            content = content[:10000] + "...(内容已截断)"
        
        return {
            "url": url,
            "title": clean_text(title),
            "content": content,
            "error": None
        }
        
    except requests.exceptions.Timeout:
        return {"url": url, "title": "", "content": "", "error": "请求超时"}
    except requests.exceptions.RequestException as e:
        return {"url": url, "title": "", "content": "", "error": f"请求错误: {str(e)}"}
    except Exception as e:
        return {"url": url, "title": "", "content": "", "error": f"解析错误: {str(e)}"}


def fetch_multiple_pages(urls: list, max_pages: int = None) -> list:
    """
    批量抓取多个网页
    
    Args:
        urls: URL 列表
        max_pages: 最大抓取数量
        
    Returns:
        抓取结果列表
    """
    if max_pages is None:
        max_pages = config.MAX_FETCH_PAGES
    
    results = []
    for i, url in enumerate(urls[:max_pages]):
        print(f"正在抓取 {i+1}/{min(len(urls), max_pages)}: {url}")
        result = fetch_page(url)
        results.append(result)
    
    return results


if __name__ == "__main__":
    # 测试抓取
    url = "https://www.python.org"
    result = fetch_page(url)
    print(f"标题: {result['title']}")
    print(f"内容长度: {len(result['content'])} 字符")
    if result['error']:
        print(f"错误: {result['error']}")
