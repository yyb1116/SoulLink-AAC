from typing import TypedDict, Optional, Dict, Any, List, Literal
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage
from app.core.config import settings
from app.core.prompts import (
    HEALTH_ASSISTANT_SYSTEM_PROMPT,
    LEVEL_1_SURVIVAL_PROMPT,
    COMPANION_PROMPT,
    AAC_FORMATTING_PROMPT
)
from app.services.memory import memory_service
from app.services.tools import mock_status_check, mock_medical_search
from langchain_openai import ChatOpenAI
import json
import logging

logger = logging.getLogger(__name__)

# =================================================================
# 状态定义 (State Definition)
# =================================================================

class HealthAgentState(TypedDict):
    """
    健康助手 Agent 的状态
    """
    user_id: str
    input_text: str
    chat_history: List[Dict[str, str]] # 新增：对话历史 [{"role": "user", "content": "..."}, ...]
    
    # 上下文信息
    patient_profile: Dict[str, Any]  # Memory MCP
    patient_status: Dict[str, Any]   # Status MCP
    medical_knowledge: Optional[str] # Medical Search MCP
    last_topic: Optional[str]        # 预测性对话
    
    # 流程控制
    intent_level: Literal["SURVIVAL", "COMPANION", "UNKNOWN"]
    intermediate_response: str       # LLM 生成的原始回复
    
    # 最终输出 (AAC 格式)
    final_output: Dict[str, Any]

# =================================================================
# 辅助函数 (Helpers)
# =================================================================

from functools import lru_cache

def _format_chat_history(chat_history: List[Dict[str, str]], limit: int = 10) -> str:
    """
    格式化对话历史，用于注入 Prompt
    """
    if not chat_history:
        return ""
    
    # 取最近 limit 条
    recent = chat_history[-limit:]
    return "\n".join([f"{msg.get('role', 'unknown')}: {msg.get('content', '')}" for msg in recent])

@lru_cache(maxsize=1)
def get_llm():
    """获取 LLM 实例 (Cached)"""
    return ChatOpenAI(
        model=settings.LLM_MODEL_NAME,
        base_url=settings.LLM_BASE_URL,
        api_key=settings.LLM_API_KEY,
        temperature=settings.LLM_TEMPERATURE
    )

def safe_parse_json(text: str) -> Dict:
    """尝试解析 JSON，包含清洗逻辑"""
    text = text.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.endswith("```"):
        text = text[:-3]
    try:
        return json.loads(text.strip())
    except:
        return {
            "text": text,
            "quick_replies": ["好的", "谢谢", "休息"],
            "list_items": []
        }

# =================================================================
# 节点 (Nodes)
# =================================================================

"""
Health Agent 架构说明:
该模块实现了基于 LangGraph 的健康助手智能体。

核心设计:
1. 解耦 (Decoupling): 
   - 状态管理 (HealthAgentState) 独立于具体逻辑。
   - 上下文加载 (Context Loader) 与推理解耦，负责对接 Memory MCP 和 Status MCP。
   - 分类器 (Classifier) 独立，负责路由。
   - 业务逻辑拆分为三个独立分支 (Survival, Living, Psychological)，便于单独维护和扩展。
2. 数据流:
   Context -> Classifier -> Branch Node -> Formatter -> Output
3. 扩展性:
   - 新增 MCP 仅需修改 context_loader_node 和 HealthAgentState。
   - 新增业务场景仅需添加新的分支 Node 和路由规则。
"""

def context_loader_node(state: HealthAgentState):
    """
    [Node 1] 加载上下文: 画像, 状态, 记忆
    
    职责:
    1. 从 Memory Service 获取最新的用户画像 (含前端同步的偏好)。
    2. 从 Status Service 获取实时传感器数据。
    3. 组装成标准化的 State 供下游节点使用。
    """
    user_id = state.get("user_id", "default_user")
    
    # 1. 加载 Memory MCP (用户画像)
    # 注意: 前端调用 /api/user/profile 更新后，这里获取的就是最新数据
    profile = memory_service.get_patient_profile()
    
    # 2. 调用 Status MCP (传感器状态)
    status = mock_status_check()
    
    # 3. 简单的 last_topic 模拟 (实际应从 DB 取)
    # 这里暂时假设 state 中可能已经传过来了，或者是空的
    
    return {
        "patient_profile": profile,
        "patient_status": status
    }

def classifier_node(state: HealthAgentState):
    """
    [Node 2] 意图分级分类器
    """
    llm = get_llm()
    text = state["input_text"]
    status = state["patient_status"]
    profile = state["patient_profile"]
    
    # 格式化历史记录 (分类器也需要看历史，避免打断上下文)
    chat_history = state.get("chat_history", [])
    history_context = _format_chat_history(chat_history, limit=3)
    
    # 格式化 System Prompt
    system_prompt_filled = HEALTH_ASSISTANT_SYSTEM_PROMPT.format(
        patient_profile=json.dumps(profile, ensure_ascii=False),
        vital_signs=json.dumps(status, ensure_ascii=False)
    )
    
    # 构建 Prompt
    prompt_content = f"""
    {system_prompt_filled}
    
    当前任务：判断用户输入的意图等级。
    
    【近期对话上下文】
    {history_context}
    
    【当前输入信息】
    用户输入: "{text}"
    生理传感器状态: 血氧 {status['spo2']}%, 心率 {status['heart_rate']}
    
    【分类标准】
    1. SURVIVAL: 仅限极度紧急情况（呼吸困难、剧烈疼痛、血氧<90%、"救命"）。
    2. COMPANION: 默认模式。包括所有日常对话、生活需求、医学咨询、情感交流。
    
    请仅输出分类标签 (SURVIVAL / COMPANION)。
    """
    
    response = llm.invoke([SystemMessage(content=prompt_content)]).content.strip().upper()
    
    # 简单的后处理防错
    if "SURVIVAL" in response:
        intent = "SURVIVAL"
    else:
        intent = "COMPANION" # 默认兜底
        
    # 如果传感器数据异常，强制升级为 SURVIVAL
    if status["status"] == "critical":
        intent = "SURVIVAL"
        
    return {"intent_level": intent}

def survival_node(state: HealthAgentState):
    """
    [Node 3a] 生存模式处理
    """
    llm = get_llm()
    text = state["input_text"]
    status = state["patient_status"]
    
    # 格式化 Prompt
    prompt_filled = LEVEL_1_SURVIVAL_PROMPT.format(
        vital_signs=json.dumps(status, ensure_ascii=False)
    )
    
    prompt = f"""
    {prompt_filled}
    
    用户输入: {text}
    
    请生成简短的急救建议和报警信息。
    """
    
    response = llm.invoke([SystemMessage(content=prompt)]).content
    return {"intermediate_response": response}

def companion_node(state: HealthAgentState):
    """
    [Node 3b] 全能陪伴模式 (含医学搜索 + 记忆 + 共情)
    """
    llm = get_llm()
    text = state["input_text"]
    profile = state["patient_profile"]
    
    # 1. 总是尝试搜索医学知识 (作为上下文补充，无论用不用)
    # 这样模型如果发现是医学问题，可以直接用；如果不是，就忽略
    search_result = mock_medical_search(text)
    
    # 2. 格式化历史记录
    chat_history = state.get("chat_history", [])
    history_str = _format_chat_history(chat_history, limit=10)
    
    # 3. 构建 Prompt
    profile_str = json.dumps(profile, ensure_ascii=False)
    
    prompt_filled = COMPANION_PROMPT.format(
        patient_profile=profile_str
    )
    
    prompt = f"""
    {prompt_filled}
    
    【医学数据库检索结果】
    {search_result}
    
    【近期对话历史】
    {history_str}
    
    用户当前输入: {text}
    
    请结合所有信息（医学知识、记忆、历史），生成像朋友一样的回复。
    """
    
    response = llm.invoke([SystemMessage(content=prompt)]).content
    return {
        "intermediate_response": response,
        "medical_knowledge": search_result
    }

def aac_formatter_node(state: HealthAgentState):
    """
    [Node 4] AAC 格式化输出
    """
    llm = get_llm()
    raw_response = state["intermediate_response"]
    
    prompt = f"""
    {AAC_FORMATTING_PROMPT}
    
    原始回复内容:
    {raw_response}
    
    请将其转换为 JSON 格式。
    """
    
    json_str = llm.invoke([SystemMessage(content=prompt)]).content
    final_output = safe_parse_json(json_str)
    
    return {"final_output": final_output}

# =================================================================
# 图构建 (Graph Construction)
# =================================================================

def get_health_agent_graph():
    """
    构建并返回 Health Agent 状态图
    """
    if not settings.ENABLE_HEALTH_AGENT:
        return None

    workflow = StateGraph(HealthAgentState)
    
    # 添加节点
    workflow.add_node("context_loader", context_loader_node)
    workflow.add_node("classifier", classifier_node)
    workflow.add_node("survival_branch", survival_node)
    workflow.add_node("companion_branch", companion_node)
    workflow.add_node("aac_formatter", aac_formatter_node)
    
    # 设置入口
    workflow.set_entry_point("context_loader")
    
    # 设置边
    workflow.add_edge("context_loader", "classifier")
    
    # 条件路由
    def route_intent(state: HealthAgentState):
        return state["intent_level"].lower() + "_branch"
        
    workflow.add_conditional_edges(
        "classifier",
        route_intent,
        {
            "survival_branch": "survival_branch",
            "companion_branch": "companion_branch"
        }
    )
    
    # 汇聚到格式化节点
    workflow.add_edge("survival_branch", "aac_formatter")
    workflow.add_edge("companion_branch", "aac_formatter")
    
    # 结束
    workflow.add_edge("aac_formatter", END)
    
    return workflow.compile()
