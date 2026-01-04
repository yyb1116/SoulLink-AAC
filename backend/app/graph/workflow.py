# 导入类型提示，用于定义状态字典和函数签名
from typing import TypedDict, Optional, Dict, Any, List

# 导入 LangGraph 的核心组件：状态图和结束节点
from langgraph.graph import StateGraph, END

# 导入 LangChain 的消息类型，用于构建 LLM 的对话上下文
from langchain_core.messages import SystemMessage, HumanMessage

# 导入项目配置，获取 API Key、模型名称等全局配置
from app.core.config import settings

# 导入提示词模板和辅助函数，用于构建系统提示
from app.core.prompts import SYSTEM_PROMPT_SHORT, extract_relevant_prompts

# 导入缓存服务单例，用于读写 LRU 缓存
from app.services.cache import cache_service

# 导入限流服务单例，用于请求频率控制
from app.services.rate_limiter import rate_limiter

# 导入 JSON 库，用于处理 LLM 返回的结构化数据
import json

# 导入日志模块，用于记录运行时信息和错误
import logging

# 获取当前模块的日志记录器
logger = logging.getLogger(__name__)

# 定义图的状态字典，所有节点通过读写此字典进行通信
class AgentState(TypedDict):
    """
    Agent 状态定义 (State Schema)
    在 LangGraph 的各个节点之间传递数据
    """
    text: str  # 用户输入的原始文本
    preference: Optional[str]  # 用户的输入偏好（如风格、长度等）
    result: Optional[Dict[str, Any]]  # 最终处理结果（包含补全词和句子）
    error: Optional[str]  # 错误信息（如果发生错误）
    from_cache: bool  # 标记结果是否来自缓存

# =================================================================
# 节点定义 (Nodes)
# =================================================================

def check_cache_node(state: AgentState):
    """
    [Node 1] 检查缓存节点
    
    流程:
    1. 根据输入文本生成唯一的 Cache Key
    2. 查询内存中的 LRU 缓存
    3. 如果命中，标记 from_cache=True，流程将直接跳转到结束
    """
    # 从状态中提取用户输入和偏好
    text = state.get("text", "")
    preference = state.get("preference")
    
    # 生成唯一的缓存键
    key = cache_service.get_cache_key(text, preference)
    # 尝试获取缓存数据
    cached = cache_service.get_cached_response(key)
    
    # 如果命中缓存
    if cached:
        logger.info(f"缓存命中，Key: {key}")
        # 返回结果并标记 from_cache 为 True，后续将直接结束流程
        return {"result": cached, "from_cache": True}
    
    # 如果未命中，标记 from_cache 为 False，继续后续流程
    return {"from_cache": False}

def rate_limit_node(state: AgentState):
    """
    [Node 2] 限流检查节点
    
    流程:
    1. 调用全局 RateLimiter 服务
    2. 检查每分钟和每秒的请求数限制
    3. 如果超限，抛出 HTTP 429 异常 (由 FastAPI 捕获，不进入 LLM 调用)
    """
    # 调用限流服务检查当前请求是否允许
    rate_limiter.check_rate_limit()
    # 检查通过，返回空字典更新状态（无实际变更）
    return {}

# 导入记忆服务单例，用于获取用户高频句
from app.services.memory import memory_service

def call_model_node(state: AgentState):
    """
    [Node 3] 调用大模型节点
    
    流程:
    1. 构建 Prompt (包含 System Prompt, 用户输入, RAG 上下文)
    2. 调用 LLM (支持主备切换，支持本地模型)
    3. 解析 JSON 结果
    4. 处理异常和 429 限流
    """
    # 提取输入上下文
    text = state.get("text", "")
    preference = state.get("preference")
    
    # 获取记忆数据（高频句）
    frequent_sentences = memory_service.get_frequent_sentences(limit=5)
    
    # 根据输入提取相关提示词上下文（如 RAG 增强）
    additional_context = extract_relevant_prompts(text, preference, frequent_sentences)
    # 拼接完整的系统提示词
    full_system_prompt = SYSTEM_PROMPT_SHORT + additional_context
    
    # 构建发送给 LLM 的消息列表
    messages = [
        SystemMessage(content=full_system_prompt),
        HumanMessage(content=f"用户输入：{text}\n输入偏好：{preference or '无'}")
    ]
    
    # -----------------------------------------------------------
    # 1. 优先尝试本地模型 (如果启用)
    # -----------------------------------------------------------
    if settings.ENABLE_LOCAL_MODEL:
        try:
            logger.info(f"正在调用本地模型: {settings.LOCAL_MODEL_NAME} @ {settings.LOCAL_MODEL_URL}")
            content = invoke_completion_llm(
                messages, 
                settings.LOCAL_MODEL_NAME, 
                settings.LOCAL_MODEL_URL, 
                "ollama" # 本地模型通常不需要真实 Key，传占位符
            )
            parsed_result = parse_json_safely(content)
            return {"result": parsed_result}
        except Exception as e:
            logger.error(f"本地模型调用失败: {e}")
            # 如果本地模型失败，可以选择是否降级到云端模型
            # 这里简单起见，如果启用了本地模型但失败，直接报错或返回错误
            # 也可以设计为继续尝试云端模型
            pass 

    # -----------------------------------------------------------
    # 2. 尝试调用云端主模型
    # -----------------------------------------------------------
    try:
        content = invoke_completion_llm(messages, settings.LLM_MODEL_NAME, settings.LLM_BASE_URL, settings.LLM_API_KEY)
        
        # 安全解析返回的 JSON 字符串
        parsed_result = parse_json_safely(content)
        # 成功返回结果
        return {"result": parsed_result}
        
    except Exception as e:
        # 记录主模型调用错误
        logger.error(f"主模型调用失败: {e}")
        
        # 检查是否为 429 限流错误或配额不足
        if "429" in str(e) or "Throttling" in str(e):
            # 触发长冷却机制，暂停服务一段时间
            rate_limiter.trigger_cooldown()
        
        # -----------------------------------------------------------
        # 3. 尝试调用兜底 (备用) 模型
        # -----------------------------------------------------------
        if settings.ENABLE_FALLBACK:
            try:
                logger.info("尝试调用备用模型...")
                fallback_base_url = settings.FALLBACK_BASE_URL or settings.LLM_BASE_URL
                fallback_api_key = settings.FALLBACK_API_KEY or settings.LLM_API_KEY
                content = invoke_completion_llm(messages, settings.FALLBACK_MODEL, fallback_base_url, fallback_api_key)
                parsed_result = parse_json_safely(content)
                return {"result": parsed_result}
            except Exception as fb_e:
                # 备用模型也失败，记录错误
                logger.error(f"备用模型调用失败: {fb_e}")
                return {"error": str(fb_e)}
        
        # 如果未启用兜底或兜底失败，返回错误信息
        return {"error": str(e)}


def invoke_completion_llm(messages: List[Any], model_name: str, base_url: Optional[str], api_key: Optional[str]) -> str:
    """
    通用 LLM 调用辅助函数
    支持 OpenAI 格式的接口 (包括 OpenAI, DeepSeek, Ollama/LocalAI 等)
    """
    if not model_name or not model_name.strip():
        raise RuntimeError("Model Name is required")
    
    # 对于本地模型，API Key 可能是可选的，但 ChatOpenAI 需要非空值
    if not api_key:
        api_key = "sk-placeholder" # 占位符，防止校验失败

    from langchain_openai import ChatOpenAI

    # 初始化 ChatOpenAI 客户端
    # 这是一个通用的 OpenAI 协议客户端，适用于所有兼容 OpenAI 接口的服务
    llm = ChatOpenAI(
        model=model_name,
        base_url=base_url,
        api_key=api_key,
        temperature=settings.LLM_TEMPERATURE,
        max_retries=settings.LLM_MAX_RETRIES,
        timeout=settings.LLM_REQUEST_TIMEOUT,
    )
    return llm.invoke(messages).content

def update_cache_node(state: AgentState):
    """
    [Node 4] 更新缓存节点
    
    流程:
    1. 检查是否有有效结果
    2. 检查结果是否是新生成的 (from_cache=False)
    3. 写入 LRU 缓存，供后续请求复用
    """
    # 仅当有结果且不是来自缓存（即新生成的结果）时才更新
    if state.get("result") and not state.get("from_cache"):
        text = state.get("text", "")
        preference = state.get("preference")
        # 生成 Key
        key = cache_service.get_cache_key(text, preference)
        # 写入缓存
        cache_service.set_cached_response(key, state["result"])
    return {}

def parse_json_safely(text: str) -> Dict[str, Any]:
    """
    辅助函数：安全解析 JSON
    包含 Markdown 清洗和文本提取兜底策略
    """
    text = text.strip()
    # 移除 Markdown 代码块标记（```json ... ```）
    if text.startswith("```json"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()
    
    try:
        # 尝试标准 JSON 解析
        data = json.loads(text)
        # 简单验证数据结构是否符合预期
        if "words" in data and "sentences" in data:
            return data
    except json.JSONDecodeError:
        # 解析失败，忽略错误，进入兜底逻辑
        pass
        
    # 兜底解析：按行分割，简单提取前几行作为单词和句子
    # 防止因模型输出格式微小错误导致整个请求失败
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    return {
        "words": lines[:5], # 取前5行作为单词
        "sentences": lines[5:10] if len(lines) > 5 else [] # 取接下来的5行作为句子
    }

# =================================================================
# 图构建 (Graph Construction)
# =================================================================

# 初始化状态图
workflow = StateGraph(AgentState)

# 添加节点到图中
workflow.add_node("check_cache", check_cache_node)
workflow.add_node("rate_limit", rate_limit_node)
workflow.add_node("call_model", call_model_node)
workflow.add_node("update_cache", update_cache_node)

# 设置图的入口点，从检查缓存开始
workflow.set_entry_point("check_cache")

# 定义路由逻辑：判断缓存是否命中
def route_cache(state: AgentState):
    # 如果命中缓存
    if state.get("from_cache"):
        return "end" # 直接跳转到结束
    return "rate_limit" # 否则进入限流检查

# 添加条件边：根据 route_cache 的返回值决定下一跳
workflow.add_conditional_edges(
    "check_cache", # 起点
    route_cache,   # 路由函数
    {
        "end": END, # 映射：end -> 结束
        "rate_limit": "rate_limit" # 映射：rate_limit -> 限流节点
    }
)

# 添加普通边：构建线性处理流程
workflow.add_edge("rate_limit", "call_model") # 限流通过 -> 调用模型
workflow.add_edge("call_model", "update_cache") # 模型返回 -> 更新缓存
workflow.add_edge("update_cache", END) # 更新缓存 -> 结束

# 编译图，生成可执行的应用对象
app_graph = workflow.compile()
