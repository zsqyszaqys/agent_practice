# backend/app/agents/strategy_manager_simple.py
import random
from typing import List


class SimpleStrategyManager:
    def __init__(self):
        self.strategies = [
            "socratic_questioning",  # 苏格拉底式提问
            "counter_argument",  # 提出反方论点
            "perspective_shift",  # 视角转换
            "default"  # 默认对话
        ]

    def select_strategy(self, user_message: str, emotion_score: float,
                        history: List[dict]) -> str:
        """根据上下文选择策略"""

        # 如果是对话开始，使用温和策略
        if len(history) < 2:
            return random.choice(["socratic_questioning", "perspective_shift"])

        # 根据情绪调整策略
        if emotion_score > 0.7:
            # 情绪高涨时使用温和策略
            return "perspective_shift"
        elif emotion_score < 0.3:
            # 情绪平稳时可适度挑战
            return random.choice(["counter_argument", "socratic_questioning"])

        # 避免连续使用相同策略
        if history:
            last_ai_messages = [msg for msg in history[-3:] if msg.get("role") == "assistant"]
            if last_ai_messages:
                last_strategy = last_ai_messages[-1].get("strategy")
                available = [s for s in self.strategies if s != last_strategy]
                if available:
                    return random.choice(available)

        return random.choice(self.strategies)