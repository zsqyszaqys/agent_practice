from typing import List, Dict, Any
from collections import deque
import json


class MemoryManager:
    def __init__(self, max_history: int = 10):
        self.max_history = max_history
        self.user_memories = {}

    def update_memory(self, user_id: str, message: Dict[str, Any]):
        """更新用户记忆"""
        if user_id not in self.user_memories:
            self.user_memories[user_id] = {
                "history": deque(maxlen=self.max_history),
                "preferences": {},
                "argument_patterns": [],
                "knowledge_level": 0.5
            }

        memory = self.user_memories[user_id]
        memory["history"].append(message)

        # 更新知识水平评估（简单版）
        if message["role"] == "user":
            content = message["content"]
            # 简单评估：长文本、使用专业术语表示知识水平较高
            if len(content) > 100:
                memory["knowledge_level"] = min(1.0, memory["knowledge_level"] + 0.05)
            if any(term in content for term in ["研究表明", "数据表明", "根据", "理论"]):
                memory["knowledge_level"] = min(1.0, memory["knowledge_level"] + 0.1)

    def get_relevant_history(self, user_id: str, current_topic: str = None) -> List[Dict]:
        """获取相关历史"""
        if user_id not in self.user_memories:
            return []

        history = list(self.user_memories[user_id]["history"])

        # 如果有话题，优先返回相关历史
        if current_topic:
            relevant = [msg for msg in history if current_topic in msg.get("content", "")]
            if relevant:
                return relevant[-3:]  # 返回最近3条相关记录

        return history[-5:]  # 返回最近5条记录

    def get_user_profile(self, user_id: str) -> Dict[str, Any]:
        """获取用户画像"""
        if user_id not in self.user_memories:
            return {"knowledge_level": 0.5, "engagement": 0.5, "preferences": {}}

        memory = self.user_memories[user_id]
        return {
            "knowledge_level": memory["knowledge_level"],
            "engagement": len(memory["history"]) / self.max_history,
            "preferences": memory["preferences"]
        }