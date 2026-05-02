# -*- coding: utf-8 -*-
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from searcher import search
from fetcher import fetch_multiple_pages
from llm_client import analyze_content

query = "Python asyncio 是什么"

print("Step 1: 搜索...")
results = search(query, max_results=5)
print(f"找到 {len(results)} 个结果")

for i, r in enumerate(results, 1):
    print(f"  {i}. {r['title'][:50]}")

print("\nStep 2: 抓取网页...")
urls = [r['url'] for r in results]
pages = fetch_multiple_pages(urls, max_pages=3)

success = sum(1 for p in pages if not p.get('error'))
print(f"成功抓取 {success}/{len(pages)} 个页面")

print("\nStep 3: AI 分析中...\n")
print("=" * 50)
for chunk in analyze_content(query, pages, 'siliconflow-deepseek'):
    if chunk:
        print(chunk, end='', flush=True)
print("\n" + "=" * 50)
print("\n完成!")
