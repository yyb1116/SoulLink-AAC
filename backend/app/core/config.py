import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

# 计算项目根目录路径，用于定位 .env 文件和其他资源
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

class Settings(BaseSettings):
    """
    系统全局配置类
    优先从环境变量或 .env 文件中读取配置
    """
    
    # =================================================================
    # 基础配置
    # =================================================================
    # 后端服务名称，用于 FastAPI 文档标题等展示
    PROJECT_NAME: str = "SoulLink-backend"
    # 当前后端版本号，/api/health 等接口会返回，便于排查版本问题
    VERSION: str = "2.0.0"
    # 统一的 API 前缀，前端所有接口都基于此路径挂载 (例如 /api/complete)
    API_V1_STR: str = "/api"
    
    # =================================================================
    # LLM (大语言模型) 配置 - 主模型
    # =================================================================
    # 模型名称 (如 "qwen-plus", "gpt-4", "gemma-2-9b")
    LLM_MODEL_NAME: str = ""
    # 模型 API Base URL (如使用 OpenAI 格式的第三方服务或本地服务)
    LLM_BASE_URL: Optional[str] = None
    # 模型 API Key
    LLM_API_KEY: Optional[str] = None
    # 采样温度，控制输出的随机性 (0.0 - 1.0)，较低的值更确定，较高的值更发散
    LLM_TEMPERATURE: float = 0.7

    # 最大重试次数
    LLM_MAX_RETRIES: int = 3
    # 请求超时时间 (秒)
    LLM_REQUEST_TIMEOUT: int = 30
    
    # =================================================================
    # 兜底 (Fallback) 配置
    # =================================================================
    # 是否启用备用模型，当主模型调用失败（如 429、服务不可用）时自动切换
    ENABLE_FALLBACK: bool = False
    # 备用模型名称
    FALLBACK_MODEL: str = ""
    # 备用模型 Base URL
    FALLBACK_BASE_URL: Optional[str] = None
    # 备用模型 API Key
    FALLBACK_API_KEY: Optional[str] = None
    
    # =================================================================
    # 限流 (Rate Limiting) 配置
    # =================================================================
    # 每分钟允许的最大请求数（全局），用于保护上游大模型服务
    MAX_REQUESTS_PER_MINUTE: int = 20
    # 每秒允许的最大请求数（全局），用于避免瞬时突发流量
    MAX_REQUESTS_PER_SECOND: int = 2
    # 当检测到 429 / 配额错误后，触发的冷却时间（秒），在此期间直接拒绝请求
    COOLDOWN_AFTER_429: int = 120

    # =================================================================
    # 本地模型配置 (Local Model / Ollama / vLLM)
    # =================================================================
    # 是否优先使用本地模型。
    # 如果设置为 True，Workflow 将尝试连接本地接口。
    # 适用于无网环境或需要隐私保护的场景。
    ENABLE_LOCAL_MODEL: bool = False
    
    # 本地模型服务地址
    # 示例: 
    # - Ollama 原始 API: "http://localhost:11434/api/generate"
    # - Ollama OpenAI 兼容接口: "http://localhost:11434/v1"
    # - vLLM / LocalAI: "http://localhost:8000/v1"
    LOCAL_MODEL_URL: str = "http://localhost:11434/v1"
    
    # 本地模型名称 (例如 "qwen:7b", "gemma:2b", "llama3")
    # 需确保本地服务中已下载该模型
    LOCAL_MODEL_NAME: str = "qwen-aac"

    # =================================================================
    # 智能体 (Agent) 配置
    # =================================================================
    # 是否启用健康助手智能体 (Health Agent)
    # 启用后，/api/health-chat 接口将使用 Tool Calling Agent 进行推理
    ENABLE_HEALTH_AGENT: bool = True

    # =================================================================
    # 其他配置
    # =================================================================
    # 本地词典文件路径，用于 /api/dictionary 接口
    DICTIONARY_PATH: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=os.path.join(PROJECT_ROOT, ".env"),  # 指定 .env 文件路径
        env_file_encoding="utf-8",  # 指定编码
        extra="ignore",          # 忽略 .env 中多余的字段，防止报错
    )

settings = Settings()
