import time
import threading
from typing import Optional, Dict, Any, Tuple
from collections import OrderedDict

class CacheService:
    """
    全局缓存服务 (Cache Service) - 单例模式
    
    实现了线程安全的 LRU (Least Recently Used) 缓存策略，并带有 TTL (Time To Live) 过期机制。
    用于缓存大模型的补全结果，减少 API 调用成本并降低延迟。
    """
    _instance = None
    
    # 缓存最大容量 (条目数)
    MAX_SIZE = 50
    # 缓存过期时间 (秒)
    TTL_SECONDS = 600
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(CacheService, cls).__new__(cls)
            # 使用 OrderedDict 实现有序字典，方便 LRU 操作 (Python 3.7+ dict 也是有序的，但 OrderedDict 提供了 move_to_end 等便捷方法)
            # 存储结构: { key: (data, timestamp) }
            cls._instance.request_cache: OrderedDict[str, Tuple[Dict[str, Any], float]] = OrderedDict()
            # 线程锁，确保多线程并发访问时的安全性 (FastAPI 是异步/多线程环境)
            cls._instance.cache_lock = threading.Lock()
        return cls._instance

    def get_cache_key(self, text: str, input_preference: Optional[str] = None) -> str:
        """
        根据输入文本和偏好生成唯一的缓存 Key
        """
        return f"{text}_{input_preference or 'none'}"

    def get_cached_response(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """
        获取缓存内容
        
        机制：
        1. 加锁保证线程安全
        2. 检查 Key 是否存在
        3. 检查是否过期 (TTL)
        4. 如果命中且未过期，将该条目移动到字典末尾 (标记为最近使用)，实现 LRU 逻辑
        5. 如果过期，则删除该条目
        """
        with self.cache_lock:
            if cache_key in self.request_cache:
                cached_data, timestamp = self.request_cache[cache_key]
                
                # 检查 TTL (过期时间)
                if time.time() - timestamp < self.TTL_SECONDS:
                    # LRU 核心操作：命中后移到末尾，表示最近刚被使用过
                    self.request_cache.move_to_end(cache_key)
                    return cached_data
                else:
                    # 已过期，删除
                    del self.request_cache[cache_key]
        return None

    def set_cached_response(self, cache_key: str, response_data: Dict[str, Any]) -> None:
        """
        写入缓存内容
        
        机制：
        1. 加锁保证线程安全
        2. 如果 Key 已存在，更新数据并移动到末尾
        3. 如果 Key 不存在，插入新数据到末尾
        4. 检查容量是否超过 MAX_SIZE
        5. 如果超过，弹出字典最前面的条目 (最早未被使用的)，实现 LRU 淘汰
        """
        with self.cache_lock:
            # 更新或插入缓存
            self.request_cache[cache_key] = (response_data, time.time())
            # 标记为最近使用 (移到末尾)
            self.request_cache.move_to_end(cache_key)
            
            # LRU 淘汰策略：如果超过最大容量，移除最旧的条目 (第一个)
            if len(self.request_cache) > self.MAX_SIZE:
                # popitem(last=False) 移除第一个元素 (FIFO 顺序，即最久未使用的)
                self.request_cache.popitem(last=False)

cache_service = CacheService()
