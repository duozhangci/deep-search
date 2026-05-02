"""
深度搜索系统 - 多模式版本
支持快速搜索、全面搜索、深度搜索三种模式
"""
from searcher import search_all
from fetcher import fetch_multiple_pages
from llm_client import analyze_content
import config


# 预设配置（根据用户要求调整）
SEARCH_MODES = {
    "搜索": {
        "name": "快速搜索",
        "description": "快速了解，约 1-2 分钟",
        "total_pages": 15,
        "iterations": 3,
        "search_per_iteration": 20,
        "fetch_per_iteration": 5,
        "analyze_per_iteration": True
    },
    "全面搜索": {
        "name": "全面搜索",
        "description": "全面调研，约 15-20 分钟",
        "total_pages": 50,
        "iterations": 5,
        "search_per_iteration": 50,
        "fetch_per_iteration": 10,
        "analyze_per_iteration": True
    },
    "深度搜索": {
        "name": "深度搜索",
        "description": "最大范围搜索，约 30-40 分钟",
        "total_pages": 100,
        "iterations": 10,
        "search_per_iteration": 50,
        "fetch_per_iteration": 10,
        "analyze_per_iteration": True
    }
}


def detect_mode(text: str) -> str:
    """
    从文本中检测搜索模式
    
    Args:
        text: 用户输入的文本
        
    Returns:
        模式名称
    """
    text = text.lower()
    
    if "深度搜索" in text or "深度" in text:
        return "深度搜索"
    elif "全面搜索" in text or "全面" in text:
        return "全面搜索"
    else:
        return "搜索"


def estimate_time(total_pages):
    """预估时间"""
    seconds = total_pages * 7.5
    if seconds < 60:
        return f"{int(seconds)} 秒"
    elif seconds < 3600:
        return f"{int(seconds / 60)} 分钟"
    else:
        return f"{int(seconds / 3600)} 小时"


def deep_search(
    query: str,
    mode: str = "搜索",
    silent: bool = False
):
    """
    多模式深度搜索
    
    Args:
        query: 搜索关键词
        mode: 搜索模式 ("搜索", "全面搜索", "深度搜索")
        silent: 静默模式（不打印进度，用于 API 调用）
        
    Returns:
        搜索结果字典
    """
    # 获取配置
    if mode not in SEARCH_MODES:
        mode = "搜索"
    
    cfg = SEARCH_MODES[mode]
    mode_name = cfg["name"]
    total_pages = cfg["total_pages"]
    iterations = cfg["iterations"]
    search_per_iteration = cfg["search_per_iteration"]
    fetch_per_iteration = cfg["fetch_per_iteration"]
    analyze_per_iteration = cfg.get("analyze_per_iteration", True)
    model = "siliconflow-deepseek"
    
    # 日志输出
    log = [] if silent else None
    
    def p(msg):
        if silent:
            log.append(msg)
        else:
            print(msg)
    
    # 显示搜索计划
    p("=" * 60)
    p(f"🔍 {mode_name}")
    p("=" * 60)
    p(f"问题: {query}")
    p(f"配置: {iterations} 轮 × 搜索 {search_per_iteration} 个 × 抓取 {fetch_per_iteration} 个")
    p(f"目标: 总共抓取 {total_pages} 个页面")
    p(f"预估时间: {estimate_time(total_pages)}")
    p("=" * 60)
    
    # 开始搜索
    all_pages = []
    all_summaries = []
    seen_urls = set()
    
    for i in range(1, iterations + 1):
        p(f"\n{'='*60}")
        p(f"第 {i}/{iterations} 轮")
        p(f"{'='*60}")
        
        if len(all_pages) >= total_pages:
            p(f"\n✅ 已达到目标 {total_pages} 个页面")
            break
        
        # 搜索
        p(f"\n[搜索] 获取 {search_per_iteration} 个结果...")
        results = search_all(query, max_results=search_per_iteration)
        
        if not results:
            p("没有更多搜索结果")
            break
        
        # 过滤已抓取的 URL
        new_results = [r for r in results if r['url'] not in seen_urls]
        p(f"[去重] {len(new_results)} 个新链接（过滤 {len(results) - len(new_results)} 个重复）")
        
        if not new_results:
            p("所有链接已抓取过，跳过本轮")
            continue
        
        remaining = total_pages - len(all_pages)
        fetch_count = min(fetch_per_iteration, remaining, len(new_results))
        
        # 抓取
        p(f"\n[抓取] 获取 {fetch_count} 个页面...")
        urls = [r['url'] for r in new_results[:fetch_count * 3]]
        pages = fetch_multiple_pages(urls, max_pages=fetch_count)
        
        for p_item in pages:
            seen_urls.add(p_item['url'])
        
        valid_pages = [p_item for p_item in pages if not p_item.get('error') and p_item.get('content')]
        p(f"[成功] 抓取 {len(valid_pages)} 个有效页面")
        
        if not valid_pages:
            p("没有有效内容，跳过本轮")
            continue
        
        all_pages.extend(valid_pages)
        
        # 分析本轮
        if analyze_per_iteration:
            p(f"\n[分析] 生成第 {i} 轮总结...\n")
            p("-" * 60)
            
            summary = ""
            for chunk in analyze_content(query, valid_pages, model):
                if chunk:
                    if not silent:
                        print(chunk, end='', flush=True)
                    summary += chunk
            p("\n" + "-" * 60)
            
            all_summaries.append({
                "iteration": i,
                "pages_count": len(valid_pages),
                "summary": summary
            })
        
        p(f"\n[进度] 已抓取 {len(all_pages)}/{total_pages} 个页面")
    
    # 最终汇总
    p(f"\n{'='*60}")
    p("✅ 搜索完成")
    p(f"{'='*60}")
    p(f"总迭代轮次: {min(i, iterations)}")
    p(f"总抓取页面: {len(all_pages)}")
    p(f"去重后唯一URL: {len(seen_urls)}")
    
    # 生成最终报告
    final_report = ""
    if all_pages:
        p(f"\n[最终报告] 整合所有 {len(all_pages)} 个页面内容...\n")
        p("=" * 60)
        
        for chunk in analyze_content(query, all_pages, model):
            if chunk:
                if not silent:
                    print(chunk, end='', flush=True)
                final_report += chunk
        p("\n" + "=" * 60)
    
    return {
        "query": query,
        "mode": mode_name,
        "iterations": min(i, iterations),
        "total_pages": len(all_pages),
        "unique_urls": len(seen_urls),
        "final_report": final_report,
        "summaries": all_summaries,
        "log": log
    }


if __name__ == "__main__":
    import sys
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("\n深度搜索系统")
    print("=" * 40)
    print("触发词:")
    print("  搜索 XXX       → 快速搜索 (15页)")
    print("  全面搜索 XXX   → 全面搜索 (50页)")
    print("  深度搜索 XXX   → 深度搜索 (100页)")
    print("=" * 40)
    
    text = input("\n请输入搜索指令: ").strip()
    
    # 检测模式
    mode = detect_mode(text)
    
    # 提取查询内容（移除模式关键词）
    query = text
    for keyword in ["深度搜索", "全面搜索", "搜索"]:
        query = query.replace(keyword, "").strip()
    
    if query:
        print(f"\n检测到模式: {mode}")
        print(f"搜索内容: {query}\n")
        result = deep_search(query, mode=mode)
