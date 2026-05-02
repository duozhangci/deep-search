"""
深度搜索系统 - Streamlit UI
"""
import streamlit as st
from searcher import search
from fetcher import fetch_multiple_pages
from llm_client import analyze_content
import config
import time


# 页面配置
st.set_page_config(
    page_title="深度搜索系统",
    page_icon="🔍",
    layout="wide"
)

# 标题
st.title("🔍 深度搜索系统")
st.caption("搜索 → 抓取 → 分析 → 报告")

# 侧边栏配置
with st.sidebar:
    st.header("⚙️ 设置")
    
    # 模型选择
    model_options = {config.MODELS[k]["name"]: k for k in config.MODELS}
    selected_model_name = st.selectbox(
        "选择模型",
        options=list(model_options.keys()),
        index=0
    )
    selected_model_key = model_options[selected_model_name]
    
    # 搜索参数
    max_results = st.slider("搜索结果数", 3, 15, config.MAX_SEARCH_RESULTS)
    max_pages = st.slider("抓取页面数", 1, 10, config.MAX_FETCH_PAGES)
    
    st.divider()
    st.caption("支持的模型:")
    for key, m in config.MODELS.items():
        st.caption(f"- {m['name']}")

# 主界面
query = st.text_input(
    "输入搜索问题或关键词",
    placeholder="例如: 2026年人工智能发展趋势",
    key="query_input"
)

col1, col2 = st.columns([1, 4])
with col1:
    search_btn = st.button("🔍 开始搜索", type="primary", use_container_width=True)

# 搜索历史
if "history" not in st.session_state:
    st.session_state.history = []

# 执行搜索
if search_btn and query:
    # 保存历史
    if query not in st.session_state.history:
        st.session_state.history.insert(0, query)
        st.session_state.history = st.session_state.history[:10]
    
    # 创建进度显示
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # Step 1: 搜索
    status_text.text("🔎 正在搜索...")
    search_results = search(query, max_results=max_results)
    progress_bar.progress(30)
    
    if not search_results:
        st.error("未找到搜索结果")
        st.stop()
    
    # 显示搜索结果
    status_text.text(f"✅ 找到 {len(search_results)} 个结果")
    
    with st.expander("📋 搜索结果", expanded=False):
        for i, r in enumerate(search_results, 1):
            st.markdown(f"**{i}. {r['title']}**")
            st.caption(f"🔗 {r['url']}")
            st.caption(r['snippet'][:200] + "..." if len(r['snippet']) > 200 else r['snippet'])
            st.divider()
    
    # Step 2: 抓取网页
    status_text.text("📥 正在抓取网页内容...")
    urls = [r['url'] for r in search_results[:max_pages]]
    pages = fetch_multiple_pages(urls, max_pages=max_pages)
    progress_bar.progress(60)
    
    # 显示抓取状态
    success_count = sum(1 for p in pages if not p.get('error'))
    status_text.text(f"✅ 成功抓取 {success_count}/{len(pages)} 个页面")
    
    with st.expander("📄 抓取详情", expanded=False):
        for p in pages:
            if p.get('error'):
                st.error(f"❌ {p['url']}: {p['error']}")
            else:
                st.success(f"✅ {p['title']}")
                st.caption(f"内容长度: {len(p['content'])} 字符")
    
    # Step 3: 分析
    status_text.text("🤖 正在分析内容...")
    progress_bar.progress(80)
    
    # 创建结果容器
    result_container = st.container()
    
    with result_container:
        st.subheader("📊 分析报告")
        result_text = st.empty()
        
        # 流式输出
        full_response = ""
        for chunk in analyze_content(query, pages, selected_model_key):
            full_response += chunk
            result_text.markdown(full_response)
        
        progress_bar.progress(100)
        status_text.text("✅ 分析完成!")
    
    # 显示来源
    st.divider()
    st.subheader("📚 信息来源")
    for p in pages:
        if not p.get('error'):
            st.markdown(f"- [{p['title']}]({p['url']})")

# 显示搜索历史
if st.session_state.history:
    st.divider()
    st.subheader("🕐 搜索历史")
    cols = st.columns(5)
    for i, h in enumerate(st.session_state.history[:5]):
        with cols[i]:
            if st.button(h[:15] + "...", key=f"hist_{i}"):
                st.session_state.query_input = h
                st.rerun()

# 页脚
st.divider()
st.caption("💡 提示: 选择不同的模型会影响分析质量和速度。Ollama 云端模型较慢但质量高，SiliconFlow 模型较快。")
