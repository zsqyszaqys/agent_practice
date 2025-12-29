import re
from typing import Dict, List
import numpy as np


class EmotionAnalyzer:
    def __init__(self):
        # 情感关键词词典
        self.emotion_keywords = {
            "positive": ["好", "对", "同意", "支持", "喜欢", "高兴", "开心", "满意"],
            "negative": ["不", "错", "反对", "讨厌", "生气", "愤怒", "失望", "无聊"],
            "intense": ["绝对", "肯定", "一定", "必须", "完全", "根本", "从来"],
            "uncertain": ["可能", "也许", "大概", "或许", "似乎", "好像"]
        }

        # 表情符号
        self.emojis = {
            "positive": ["😊", "😄", "👍", "👏", "❤️"],
            "negative": ["😠", "😡", "👎", "💢", "😞"],
            "neutral": ["🤔", "😐", "🙂", "🧐"]
        }

    def analyze(self, text: str) -> float:
        """分析文本情感，返回0-1之间的分数（越高表示情绪越激烈）"""

        # 基础分数
        base_score = 0.5

        # 检查关键词
        words = re.findall(r'[\u4e00-\u9fff\w]+', text.lower())

        positive_count = sum(1 for word in words if word in self.emotion_keywords["positive"])
        negative_count = sum(1 for word in words if word in self.emotion_keywords["negative"])
        intense_count = sum(1 for word in words if word in self.emotion_keywords["intense"])
        uncertain_count = sum(1 for word in words if word in self.emotion_keywords["uncertain"])

        # 检查表情符号
        for emoji_list in self.emojis.values():
            for emoji in emoji_list:
                if emoji in text:
                    if emoji_list == self.emojis["positive"]:
                        positive_count += 1
                    elif emoji_list == self.emojis["negative"]:
                        negative_count += 1

        # 计算情感分数
        emotion_diff = (positive_count - negative_count) / max(len(words), 1)
        intensity_factor = intense_count / max(len(words), 1)
        uncertainty_factor = uncertain_count / max(len(words), 1)

        # 综合分数（0-1之间）
        emotion_score = base_score + (emotion_diff * 0.2) + (intensity_factor * 0.3) - (uncertainty_factor * 0.2)

        # 限制在0-1之间
        return max(0.0, min(1.0, emotion_score))

    def get_emotion_label(self, score: float) -> str:
        """获取情感标签"""
        if score < 0.3:
            return "平静"
        elif score < 0.5:
            return "中立"
        elif score < 0.7:
            return "温和"
        elif score < 0.9:
            return "热烈"
        else:
            return "激烈"