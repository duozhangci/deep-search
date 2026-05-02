# 深度搜索系统

一个支持多引擎并行搜索、智能抓取、AI 分析的深度搜索工具。

## 功能特点

- **三种搜索模式**：快速搜索（15页）、全面搜索（50页）、深度搜索（100页）
- **多引擎并行**：DuckDuckGo + Ollama Web Search 同时搜索，自动去重
- **智能抓取**：自动提取网页正文，过滤广告和无关内容
- **AI 分析**：使用大模型对搜索结果进行深度分析和总结
- **API 接口**：提供 REST API，方便集成到其他系统

## 安装

```bash
# 克隆仓库
git clone https://github.com/your-username/deep-search.git
cd deep-search

# 安装依赖
pip install -r requirements.txt
```

## 配置

编辑 `config.py` 文件，填入你的 API Key：

```python
# Ollama 云端 API
OLLAMA_API_KEY = "your-ollama-api-key"

# SiliconFlow API
SILICONFLOW_API_KEY = "your-siliconflow-api-key"

# MiniMax Coding Plan API（可选）
MINIMAX_API_KEY = "your-minimax-api-key"
```

## 使用方法

### 命令行

```bash
# 快速搜索
python deep_search.py

# 或直接运行
python -c "from deep_search import deep_search; deep_search('你的问题', mode='搜索')"
```

### API 服务

```bash
# 启动 API 服务
python api.py

# 或使用启动脚本
start_service.bat
```

API 端点：
- `POST /search` - 发起搜索
- `GET /status/<task_id>` - 查询状态
- `GET /result/<task_id>` - 获取结果

### 搜索模式

| 触发词 | 模式 | 页面数 | 预估时间 |
|---|---|---|---|
| `搜索 XXX` | 快速搜索 | 15 页 | 1-2 分钟 |
| `全面搜索 XXX` | 全面搜索 | 50 页 | 15-20 分钟 |
| `深度搜索 XXX` | 深度搜索 | 100 页 | 30-40 分钟 |

## API 调用示例

```bash
# 发起搜索
curl -X POST http://localhost:8502/search \
  -H "Content-Type: application/json" \
  -d '{"query": "人工智能发展趋势"}'

# 查询状态
curl http://localhost:8502/status/<task_id>

# 获取结果
curl http://localhost:8502/result/<task_id>
```

## 项目结构

```
deep-search/
├── config.py           # 配置文件
├── searcher.py         # 搜索模块（DuckDuckGo + Ollama）
├── fetcher.py          # 网页抓取模块
├── llm_client.py       # LLM 分析模块
├── deep_search.py      # 主程序
├── api.py              # API 服务
├── feishu_integration.py  # 飞书集成
├── requirements.txt    # 依赖列表
└── README.md           # 说明文档
```

## 技术栈

- **搜索**：DuckDuckGo (ddgs) + Ollama Web Search
- **抓取**：requests + BeautifulSoup + lxml
- **分析**：SiliconFlow DeepSeek-V4-Flash
- **API**：Flask

## 许可证

MIT License
