from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from app.core.config import settings
from app.graph.workflow import app_graph
from app.graph.health_agent import get_health_agent_graph
from app.services.dictionary import dictionary_service
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import json
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title=settings.PROJECT_NAME, version=settings.VERSION)

# 全局缓存 Health Agent Graph
# 避免每次请求都重新编译图，提升性能
_health_agent_graph = None

# =================================================================
# CORS 配置
# =================================================================
# 允许跨域请求，方便前端开发和部署
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =================================================================
# 请求模型定义
# =================================================================

class CompletionRequest(BaseModel):
    text: str
    inputPreference: Optional[str] = None

class HealthChatRequest(BaseModel):
    message: str
    history: Optional[List[Dict[str, str]]] = Field(default_factory=list)

class FeedbackRequest(BaseModel):
    sentence: str

class UserProfile(BaseModel):
    """
    用户画像数据模型 (用于 Memory MCP 同步)
    """
    age: Optional[int] = None
    condition: Optional[str] = Field(None, description="主要症状/状况")
    hobbies: Optional[str] = Field(None, description="兴趣爱好")
    other_info: Optional[str] = Field(None, description="其他补充信息")
    scene: Optional[str] = Field(None, description="当前场景模式")

# =================================================================
# API 接口定义
# =================================================================

@app.post(settings.API_V1_STR + "/user/profile")
async def update_user_profile(profile: UserProfile):
    """
    更新用户画像接口
    
    功能:
    1. 接收前端设置面板的数据
    2. 同步到 Memory MCP (user_memory.json)
    3. 实时影响 Agent 的个性化回复
    """
    try:
        # 转换为字典并过滤 None 值
        profile_dict = {k: v for k, v in profile.dict().items() if v is not None}
        
        # 映射到 Memory Service 内部结构
        # 我们的 Memory Service 使用松散的字典结构，这里做一个简单的映射适配
        memory_update = {}
        
        if "age" in profile_dict:
            memory_update["age"] = profile_dict["age"]
            
        if "condition" in profile_dict:
            # 对应 memory.py 中的 medical_history 或 condition 字段
            memory_update["condition"] = profile_dict["condition"]
            # 同时更新 medical_history 的一部分描述，增强上下文
            memory_update["medical_history"] = f"主要症状: {profile_dict['condition']}"
            
        if "hobbies" in profile_dict:
            # 对应 memory.py 中的 life_story 或 preferences
            memory_update["preferences"] = f"兴趣爱好: {profile_dict['hobbies']}"
            memory_update["life_story"] = f"喜欢 {profile_dict['hobbies']}"
            
        if "other_info" in profile_dict:
            # 补充到 life_story
            current_story = memory_update.get("life_story", "")
            memory_update["life_story"] = f"{current_story}。{profile_dict['other_info']}"
            
        if "scene" in profile_dict:
            memory_update["current_scene"] = profile_dict["scene"]
            
        # 调用 Memory Service 更新
        memory_service.update_patient_profile_full(memory_update)
        
        return {"status": "success", "message": "Profile updated"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update profile: {str(e)}")

@app.post(settings.API_V1_STR + "/complete")
async def complete_text(request: CompletionRequest):
    """
    智能补全接口 (同步/一次性返回)
    
    功能:
    1. 接收用户输入文本
    2. 调用 LangGraph 工作流 (检查缓存 -> 限流 -> 调用 LLM -> 更新缓存)
    3. 返回候选词 (words) 和候选句 (sentences)
    """
    if not request.text:
        raise HTTPException(status_code=400, detail="Text is required")

    input_data = {
        "text": request.text, 
        "preference": request.inputPreference, 
        "from_cache": False,
        "result": None,
        "error": None
    }
    
    try:
        # 异步运行 LangGraph 工作流
        result_state = await app_graph.ainvoke(input_data)
        
        if result_state.get("error"):
            # 如果错误在图中持续存在（例如两个模型都失败）
            raise HTTPException(status_code=500, detail=result_state["error"])
            
        return result_state.get("result", {})
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



from app.services.memory import memory_service

@app.post(settings.API_V1_STR + "/feedback")
async def record_feedback(request: FeedbackRequest):
    """
    用户反馈接口
    
    功能:
    1. 记录用户选择的句子
    2. 更新用户记忆库 (Memory Service)
    3. 增加该句子的权重，使其在下次推荐中优先级更高
    """
    if request.sentence:
        memory_service.record_selection(request.sentence)
    return {"status": "success"}

@app.get(settings.API_V1_STR + "/dictionary")
async def search_dictionary(
    q: str = Query(..., description="搜索关键词（汉字、全拼或简拼）"),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=50, description="每页数量")
):
    """
    本地词库搜索接口
    
    功能:
    1. 纯本地搜索，不消耗 LLM Token
    2. 支持拼音、首字母、汉字前缀搜索
    3. 极速响应，作为 LLM 的补充
    """
    return dictionary_service.search(q, page, size)

@app.post(settings.API_V1_STR + "/health-chat")
async def health_chat(request: HealthChatRequest):
    """
    健康助手对话接口 (AAC 增强版 - 同步模式)
    
    功能:
    1. 专用的健康咨询 Agent (基于 LangGraph + MCP)
    2. 支持分级响应 (生存/生活/心理)
    3. 返回 AAC 格式化数据 (text + quick_replies + list_items)
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")

    try:
        if not settings.ENABLE_HEALTH_AGENT:
             raise HTTPException(status_code=503, detail="Health Agent is disabled in configuration.")

        agent_graph = get_health_agent_graph()
        if agent_graph is None:
             raise HTTPException(status_code=503, detail="Failed to initialize Health Agent graph.")

        # 构建初始状态
        initial_state = {
            "input_text": request.message,
            "user_id": "user_default", # 暂定默认用户，后续可对接 Auth
            "chat_history": request.history or [], # 注入对话历史
            # 其他状态由 Graph 内部节点填充
        }

        # 执行图
        result = await agent_graph.ainvoke(initial_state)
        
        # 返回最终的 AAC 格式化结果
        # result["final_output"] 包含 text, quick_replies, list_items
        return result.get("final_output", {
            "text": "系统处理异常",
            "quick_replies": ["重试"],
            "list_items": []
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Health agent error: {str(e)}")


@app.post(settings.API_V1_STR + "/health-chat/stream")
async def health_chat_stream(request: HealthChatRequest):

    """
    健康助手对话流式接口 (Server-Sent Events)
    
    **关键逻辑说明**:
    1. **流式传输 (SSE)**: 使用 text/event-stream 协议，实现打字机效果，降低用户感知延迟。
    2. **LangGraph 集成**: 异步调用 Agent 图，通过 `astream_events` 监听图内部事件。
    3. **错误处理**: 在流内部捕获异常并发送 error 事件，防止连接意外中断。
    4. **协议格式**:
       - `data: {"type": "delta", "delta": "..."}`: 增量文本块
       - `data: {"type": "done", "text": "..."}`: 完成信号及完整文本
       - `data: {"type": "error", "error": "..."}`: 错误信息
    """
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")

    async def event_generator():
        try:
            # 1. 检查功能开关
            if not settings.ENABLE_HEALTH_AGENT:
                text = "健康助手功能当前未启用。"
                yield f"data: {{\"type\": \"done\", \"text\": {json.dumps(text)} }}\n\n"
                return

            # 2. 获取图实例
            agent_graph = get_health_agent_graph()
            if agent_graph is None:
                text = "健康助手初始化失败，请联系管理员。"
                yield f"data: {{\"type\": \"done\", \"text\": {json.dumps(text)} }}\n\n"
                return

            from langchain_core.messages import HumanMessage

            messages = [HumanMessage(content=request.message)]
            full_text = ""
            
            # 3. 构造流式初始状态
            initial_state = {
                "input_text": request.message,
                "user_id": "user_default",
                "chat_history": request.history or []
            }

            # 4. 监听图事件 (LangGraph astream_events)
            # 使用 version="v1" 确保兼容性
            async for event in agent_graph.astream_events(
                initial_state, 
                version="v1"
            ):
                kind = event["event"]
                
                # 监听 Chat Model 的流式输出块 (on_chat_model_stream)
                # 这允许我们捕获 LLM 生成的每一个 token
                if kind == "on_chat_model_stream":
                    content = event["data"]["chunk"].content
                    if content:
                        # 实时推送 token
                        full_text += content
                        payload = json.dumps({"type": "delta", "delta": content})
                        yield f"data: {payload}\n\n"

            # 5. 完成处理
            # 发送 done 信号和最终完整文本，方便前端进行最终渲染或缓存
            done_payload = json.dumps({"type": "done", "text": full_text})
            yield f"data: {done_payload}\n\n"

        except Exception as e:
            # 6. 异常处理
            # 捕获流过程中的任何错误，封装为 JSON 发送给前端，而不是直接断开连接
            error_payload = json.dumps({"type": "error", "error": f"Health agent error: {str(e)}"})
            yield f"data: {error_payload}\n\n"

    # 返回 StreamingResponse，设置正确的媒体类型
    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.get(settings.API_V1_STR + "/health")
def health_check():
    """
    健康检查接口
    用于 K8s 探活或负载均衡健康检查
    """
    return {"status": "healthy", "version": settings.VERSION}

@app.get(settings.API_V1_STR + "/config")
def get_config():
    """
    配置查询接口
    前端可调用此接口获取当前的系统配置（如是否开启了兜底、限流参数等）
    """
    return {
        "model": settings.LLM_MODEL_NAME,
        "fallback_enabled": settings.ENABLE_FALLBACK,
        "rate_limits": {
            "per_minute": settings.MAX_REQUESTS_PER_MINUTE,
            "per_second": settings.MAX_REQUESTS_PER_SECOND
        },
        "local_model_enabled": settings.ENABLE_LOCAL_MODEL
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
