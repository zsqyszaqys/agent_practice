# backend/app/agents/debate_agent_simple.py
import os
import json
import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from zhipuai import ZhipuAI

from app.agents.strategy_manager_simple import SimpleStrategyManager
from app.agents.emotion_analyzer_simple import SimpleEmotionAnalyzer
from app.knowledge.retriever_simple import SimpleKnowledgeRetriever


class SimpleDebateAgent:
    def __init__(self):
        self.api_key = os.getenv("ZHIPUAI_API_KEY")
        if self.api_key:
            self.client = ZhipuAI(api_key=self.api_key)
        else:
            self.client = None

        # 初始化各模块
        self.strategy_manager = SimpleStrategyManager()
        self.emotion_analyzer = SimpleEmotionAnalyzer()
        self.knowledge_retriever = SimpleKnowledgeRetriever()

        # 对话历史存储
        self.conversations = {}

    def process_debate(self, user_id: str, user_message: str,
                       topic: Optional[str] = None, history: List[dict] = None) -> Dict[str, Any]:
        """处理辩论请求"""

        # 1. 初始化或获取对话历史
        if user_id not in self.conversations:
            self.conversations[user_id] = {
                "id": str(uuid.uuid4()),
                "user_id": user_id,
                "history": [],
                "topic": topic,
                "start_time": datetime.now().isoformat(),
                "emotion_history": []
            }

        conv = self.conversations[user_id]

        # 2. 分析用户情绪
        emotion_score = self.emotion_analyzer.analyze(user_message)
        conv["emotion_history"].append(emotion_score)

        # 3. 获取相关背景知识
        context = self.knowledge_retriever.retrieve(user_message, topic)

        # 4. 选择辩论策略
        strategy = self.strategy_manager.select_strategy(
            user_message=user_message,
            emotion_score=emotion_score,
            history=conv["history"]
        )

        # 5. 检查是否需要退让
        should_retreat = self._should_retreat(emotion_score, user_message)

        # 6. 生成回应
        if self.client:
            ai_response = self._generate_ai_response(
                user_message=user_message,
                strategy=strategy,
                context=context,
                history=conv["history"],
                emotion_score=emotion_score,
                should_retreat=should_retreat
            )
        else:
            # 如果没有配置API密钥，使用备用响应
            ai_response = self._generate_fallback_response(
                user_message=user_message,
                strategy=strategy,
                should_retreat=should_retreat
            )

        # 7. 更新对话历史
        conv["history"].append({
            "role": "user",
            "content": user_message,
            "timestamp": datetime.now().isoformat(),
            "emotion": emotion_score
        })
        conv["history"].append({
            "role": "assistant",
            "content": ai_response,
            "timestamp": datetime.now().isoformat(),
            "strategy": strategy,
            "retreated": should_retreat
        })

        # 保持历史长度
        if len(conv["history"]) > 20:  # 最多10轮对话
            conv["history"] = conv["history"][-20:]

        return {
            "ai_response": ai_response,
            "strategy_used": strategy,
            "emotion_level": float(emotion_score),
            "should_retreat": should_retreat,
            "debate_id": conv["id"],
            "context_used": context[:2] if context else []
        }

    def _generate_ai_response(self, user_message: str, strategy: str,
                              context: List[str], history: List[dict],
                              emotion_score: float, should_retreat: bool) -> str:
        """调用智谱AI生成回应"""

        # 构建系统提示
        system_prompt = """你是一个建设性对抗辩论AI助手。你的目标不是说服用户，而是帮助他们深入思考，挑战他们的观点盲区，同时保持友好的对话关系。

核心原则：
1. 建设性对抗：提出有逻辑的反方观点，但不是为了"赢"
2. 认知成长：帮助用户看到不同视角，促进深度思考
3. 关系维护：使用软化语言，适时认可用户观点
4. 适可而止：当用户情绪激动或提出有力论点时，及时退让

请使用如下的表达方式：
- "我理解你的观点，但有没有可能..."
- "另一个角度来看..."
- "你提到的观点很有趣，同时..."
- "或许我们可以从...的角度思考"

请记住：你是用户的"诤友"，敢于说"不"，但永远友善。"""

        # 添加历史上下文
        history_text = ""
        if history:
            history_text = "之前的对话：\n"
            for msg in history[-4:]:  # 最近2轮对话
                role = "用户" if msg["role"] == "user" else "AI"
                history_text += f"{role}: {msg['content']}\n"

        # 添加背景知识
        context_text = ""
        if context:
            context_text = "相关背景信息：\n" + "\n".join(context[:2]) + "\n"

        # 根据策略调整提示
        strategy_instructions = {
            "socratic_questioning": "请使用苏格拉底式提问法，通过提问帮助用户澄清和深化思考。",
            "counter_argument": "请提出一个相关的反方观点，但不是为了否定用户，而是为了扩展视野。",
            "perspective_shift": "请引导用户从不同角度思考问题，比如从不同利益相关者的视角。",
            "default": "请进行友好的建设性对话，温和地提出不同观点。"
        }

        strategy_instruction = strategy_instructions.get(strategy, strategy_instructions["default"])

        # 情绪感知提示
        if emotion_score > 0.7:
            strategy_instruction += " 检测到用户可能有些情绪，请使用更温和的语气。"
        elif emotion_score < 0.3:
            strategy_instruction += " 用户情绪较为平静，可以进行适度的思想挑战。"

        # 如果需要退让
        if should_retreat:
            strategy_instruction += " 用户可能有些抵触，请先肯定用户观点的合理性，再提出补充视角。"

        # 完整提示
        full_prompt = f"""{system_prompt}

{history_text}

{context_text}

当前用户观点：{user_message}

{strategy_instruction}

请生成一个建设性对抗的回应（150-250字）："""

        try:
            response = self.client.chat.completions.create(
                model="glm-4",
                messages=[{"role": "user", "content": full_prompt}],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"抱歉，我遇到了一些技术问题。不过我认为你的观点很有趣，{self._get_fallback_response(strategy, should_retreat)}"

    def _generate_fallback_response(self, user_message: str, strategy: str, should_retreat: bool) -> str:
        """生成备用回应（当没有API密钥时）"""

        responses = {
            "socratic_questioning": [
                f"你提到的'{user_message[:20]}...'这个观点很有意思。能详细说说你是怎么得出这个结论的吗？有没有考虑过其他可能性？",
                f"对于'{user_message[:20]}...'这个问题，我很好奇你的思考过程是怎样的？有没有什么假设前提？"
            ],
            "counter_argument": [
                f"我理解你认为{user_message[:30]}...，但有没有可能从另一个角度看，情况会有所不同？",
                f"你的观点很有启发性。同时，也有人认为相关的问题应该考虑..."
            ],
            "perspective_shift": [
                f"如果站在不同利益相关者的角度，比如从...的视角来看'{user_message[:20]}...'，可能会有不同的理解。",
                f"从短期和长期的不同时间维度来思考'{user_message[:20]}...'，可能会有新的发现。"
            ],
            "default": [
                f"谢谢分享你的观点'{user_message[:20]}...'。这让我想到...",
                f"对于'{user_message[:20]}...'，我认为这是一个值得深入探讨的话题。你有没有考虑过...？"
            ]
        }

        import random
        strategy_responses = responses.get(strategy, responses["default"])

        if should_retreat:
            retreat_responses = [
                "我理解你的立场可能有道理。",
                "也许我的表述不够准确，让我们换个角度看...",
                "你提出的观点确实值得重视..."
            ]
            return random.choice(retreat_responses) + " " + random.choice(strategy_responses)

        return random.choice(strategy_responses)

    def _get_fallback_response(self, strategy: str, should_retreat: bool) -> str:
        """获取备用的简短回应"""
        responses = {
            "socratic_questioning": "或许我们可以一起探讨这个问题的不同方面。",
            "counter_argument": "同时，其他视角也值得考虑。",
            "perspective_shift": "换个角度看问题可能会有新的启发。",
            "default": "这是一个很有深度的话题。"
        }

        base = responses.get(strategy, responses["default"])
        if should_retreat:
            return "我完全尊重你的看法。" + base
        return base

    def _should_retreat(self, emotion_score: float, user_message: str) -> bool:
        """判断是否需要退让"""
        # 基于情绪分数
        if emotion_score > 0.8:
            return True

        # 基于用户消息中的关键词
        retreat_keywords = ["够了", "不想说了", "你错了", "我不认同", "停止", "结束"]
        if any(keyword in user_message for keyword in retreat_keywords):
            return True

        # 基于消息长度（极短的消息可能表示不耐烦）
        if len(user_message.strip()) < 10:
            return True

        return False