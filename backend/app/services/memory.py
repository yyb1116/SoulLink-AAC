import json
import os
from typing import List, Dict
from collections import Counter

class MemoryService:
    """
    记忆服务 (Memory Service)
    
    功能:
    1. 记录用户的选择偏好 (Simple RAG Lite)
    2. 提供"越用越懂"的体验
    3. 基于文件持久化存储 (user_memory.json)
    """
    def __init__(self, storage_file: str = "user_memory.json"):
        self.storage_file = storage_file
        self.memory_data = self._load_memory()

    def _load_memory(self) -> Dict:
        """从 JSON 文件加载记忆数据"""
        if not os.path.exists(self.storage_file):
            return {"sentences": {}, "profile": {}}
        try:
            with open(self.storage_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "profile" not in data:
                    data["profile"] = {}
                if "sentences" not in data:
                    data["sentences"] = {}
                return data
        except Exception as e:
            print(f"Error loading memory: {e}")
            return {"sentences": {}, "profile": {}}

    def _save_memory(self):
        """保存记忆数据到 JSON 文件"""
        try:
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.memory_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Error saving memory: {e}")

    def update_patient_profile(self, key: str, value: any):
        """
        更新患者画像 (Memory MCP)
        用于记录: 诊断类型(ALS/CP), 紧急联系人, 生活偏好, 历史病历摘要
        """
        self.memory_data["profile"][key] = value
        self._save_memory()

    def update_patient_profile_full(self, profile_data: Dict[str, any]):
        """
        全量/批量更新患者画像
        用于前端设置面板保存时的同步
        """
        if not profile_data:
            return
            
        # 深度合并或直接覆盖，这里选择合并
        current_profile = self.memory_data.get("profile", {})
        # 更新字段
        for k, v in profile_data.items():
            current_profile[k] = v
            
        self.memory_data["profile"] = current_profile
        self._save_memory()

    def get_patient_profile(self) -> Dict:
        """获取完整的患者画像"""
        profile = self.memory_data.get("profile", {})
        # Ensure default structure exists for the Agent
        defaults = {
            "name": "用户",
            "condition": "ALS (肌萎缩侧索硬化)",  # Default assumption for context
            "medical_history": "确诊3年，主要症状为四肢无力，近期出现吞咽困难。",
            "life_story": "退休教师，喜欢古典音乐和海边的声音。",
            "preferences": "不喜欢被当作病人对待，希望沟通直接高效。",
            "emotional_state": "近期情绪波动较大，容易感到焦虑。"
        }
        # Merge defaults with actual data (actual data takes precedence)
        return {**defaults, **profile}

    def record_selection(self, sentence: str):
        """
        记录用户选择的句子，增加其频率计数
        当用户在前端点击某个推荐句子时调用
        """
        if not sentence or not isinstance(sentence, str):
            return

        sentence = sentence.strip()
        if not sentence:
            return

        current_count = self.memory_data["sentences"].get(sentence, 0)
        self.memory_data["sentences"][sentence] = current_count + 1
        self._save_memory()

    def get_frequent_sentences(self, limit: int = 5) -> List[str]:
        """
        获取用户最常使用的句子 Top N
        用于在 Prompt 中增强上下文，告诉大模型用户习惯说什么
        """
        sentences_counter = Counter(self.memory_data["sentences"])
        # 返回 (sentence, count) 列表，我们只需要 sentence
        return [item[0] for item in sentences_counter.most_common(limit)]

# 单例实例
memory_service = MemoryService()
