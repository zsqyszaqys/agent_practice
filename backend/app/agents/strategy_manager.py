import random
from typing import List, Dict, Any


class StrategyManager:
    def __init__(self):
        self.strategies = [
            "socratic_questioning",  # 苏格拉底式提问
            "counter_argument",  # 提出反方论点
            "evidence_challenge",  # 质疑证据
            "assumption_explore",  # 探索假设
            "consequence_explore",  # 探索后果
            "perspective_shift",  # 视角转换
            "data_support",  # 数据支持
            "expert_reference"  # 专家引用
        ]

        self.strategy_weights = {
            "socratic_questioning": 0.2,
            "counter_argument": 0.15,
            "evidence_challenge": 0.1,
            "assumption_explore": 0.15,
            "consequence_explore": 0.1,
            "perspective_shift": 0.15,
            "data_support": 0.1,
            "expert_reference": 0.05
        }

    def select_strategy(self, user_message: str, emotion_score: float,
                        history: List[Dict]) -> str:
        """根据上下文选择策略"""

        # 如果是对话开始，使用温和策略
        if len(history) < 2:
            return random.choice(["socratic_questioning", "perspective_shift"])

        # 根据情绪调整策略
        if emotion_score > 0.7:
            # 情绪高涨时使用温和策略
            return random.choice(["perspective_shift", "data_support"])
        elif emotion_score < 0.3:
            # 情绪平稳时可适度挑战
            return random.choice(["counter_argument", "evidence_challenge"])

        # 基于历史选择不同策略
        recent_strategies = [msg.get("strategy") for msg in history[-4:] if msg.get("strategy")]
        if recent_strategies:
            # 避免连续使用相同策略
            available_strategies = [s for s in self.strategies if s not in recent_strategies[-2:]]
            if available_strategies:
                return random.choice(available_strategies)

        # 默认基于权重随机选择
        strategies = list(self.strategy_weights.keys())
        weights = list(self.strategy_weights.values())
        return random.choices(strategies, weights=weights, k=1)[0]