import time
from fastapi import HTTPException, status
from app.core.config import settings

class RateLimitService:
    """
    全局限流服务 (Rate Limiter) - 单例模式
    
    功能:
    1. 保护后端服务不被过量请求压垮 (Circuit Breaker 模式的基础)
    2. 限制单个用户的请求频率，防止滥用
    3. 在上游大模型服务出现 429 错误时，自动触发冷却机制
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(RateLimitService, cls).__new__(cls)
            # 存储最近请求的时间戳列表
            cls._instance.request_times = []
            # 上次触发 429 冷却的时间戳
            cls._instance.last_429_time = 0
        return cls._instance

    def check_rate_limit(self):
        """
        检查当前请求是否允许通过
        
        抛出:
            HTTPException (429): 如果超过频率限制或在冷却期内
        """
        current_time = time.time()
        
        # 1. 检查是否处于冷却期 (Cooldown Check)
        # 当上游服务返回 429 时，系统会进入一段时间的冷却，期间拒绝所有非紧急请求
        if current_time - self.last_429_time < settings.COOLDOWN_AFTER_429:
            retry_after = int(settings.COOLDOWN_AFTER_429 - (current_time - self.last_429_time))
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"API正在冷却中，请稍后再试. Retry after {retry_after} seconds.",
                headers={"Retry-After": str(retry_after)}
            )
            
        # 2. 清理过期的请求记录
        # 滑动窗口算法：仅保留最近 60 秒内的请求记录
        self.request_times = [
            req_time for req_time in self.request_times 
            if current_time - req_time < 60
        ]
        
        # 3. 检查每分钟请求数限制 (RPM)
        if len(self.request_times) >= settings.MAX_REQUESTS_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="请求过于频繁，请稍后再试",
                headers={"Retry-After": "60"}
            )
            
        # 4. 检查每秒请求数限制 (RPS) - 防止瞬时并发过高
        recent_requests = [
            req_time for req_time in self.request_times 
            if current_time - req_time < 1
        ]
        if len(recent_requests) >= settings.MAX_REQUESTS_PER_SECOND:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="请求过于频繁，请稍后再试",
                headers={"Retry-After": "1"}
            )
            
        # 5. 记录本次请求
        self.request_times.append(current_time)
        return True

    def trigger_cooldown(self):
        """
        手动触发冷却机制
        通常在捕获到上游大模型 API 返回 429 (Too Many Requests) 或 Quota Exceeded 错误时调用
        """
        self.last_429_time = time.time()

rate_limiter = RateLimitService()
