# 深度搜索系统配置文件模板
# 复制此文件为 config.py 并填入你的 API Key

# Ollama 云端 API
OLLAMA_API_KEY = "your-ollama-api-key"
OLLAMA_HOST = "https://ollama.com"

# SiliconFlow API
SILICONFLOW_API_KEY = "your-siliconflow-api-key"
SILICONFLOW_BASE_URL = "https://api.siliconflow.cn/v1"

# MiniMax Coding Plan API（可选）
MINIMAX_API_KEY = "your-minimax-api-key"

# 可用模型
MODELS = {
    "ollama-deepseek": {
        "provider": "ollama",
        "model": "deepseek-v4-pro:cloud",
        "name": "DeepSeek V4 Pro (Ollama)"
    },
    "siliconflow-gpt54": {
        "provider": "siliconflow",
        "model": "gpt-5.4",
        "name": "GPT-5.4 (SiliconFlow)"
    },
    "siliconflow-minimax": {
        "provider": "siliconflow",
        "model": "MiniMaxAI/MiniMax-M2.5",
        "name": "MiniMax M2.5 (SiliconFlow)"
    },
    "siliconflow-deepseek": {
        "provider": "siliconflow",
        "model": "deepseek-ai/DeepSeek-V4-Flash",
        "name": "DeepSeek V4 Flash (SiliconFlow)"
    }
}

# 搜索配置
MAX_SEARCH_RESULTS = 50  # 每次搜索最大结果数
MAX_FETCH_PAGES = 20     # 最大抓取页面数
FETCH_TIMEOUT = 30       # 抓取超时时间（秒）
