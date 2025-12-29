# backend/app/agents/emotion_analyzer_simple.py
import re


class SimpleEmotionAnalyzer:
    def __init__(self):
        # 情感关键词词典
        self.emotion_keywords = {
            "positive": ["好", "对", "同意", "支持", "喜欢", "高兴", "开心", "满意", "赞成", "认可"],
            "negative": ["不", "错", "反对", "讨厌", "生气", "愤怒", "失望", "无聊", "反感", "批评"],
            "intense": ["绝对", "肯定", "一定", "必须", "完全", "根本", "从来", "永远", "彻底", "极度"],
            "uncertain": ["可能", "也许", "大概", "或许", "似乎", "好像", "说不定", "或许吧"]
        }

    def analyze(self, text: str) -> float:
        """分析文本情感，返回0-1之间的分数（越高表示情绪越激烈）"""

        # 基础分数
        base_score = 0.5

        # 检查关键词
        text_lower = text.lower()

        positive_count = sum(1 for word in self.emotion_keywords["positive"] if word in text_lower)
        negative_count = sum(1 for word in self.emotion_keywords["negative"] if word in text_lower)
        intense_count = sum(1 for word in self.emotion_keywords["intense"] if word in text_lower)
        uncertain_count = sum(1 for word in self.emotion_keywords["uncertain"] if word in text_lower)

        # 检查标点符号
        exclamation_count = text.count('!') + text.count('！')
        question_count = text.count('?') + text.count('？')

        # 计算情感分数
        emotion_diff = (positive_count - negative_count) / 10.0  # 归一化
        intensity_factor = intense_count / 10.0
        uncertainty_factor = uncertain_count / 10.0

        # 标点符号影响
        punctuation_factor = exclamation_count * 0.1 - question_count * 0.05

        # 综合分数（0-1之间）
        emotion_score = base_score + emotion_diff + intensity_factor - uncertainty_factor + punctuation_factor

        # 限制在0-1之间
        return max(0.0, min(1.0, emotion_score))