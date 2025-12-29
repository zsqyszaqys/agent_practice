# backend/app/knowledge/retriever_simple.py
import json
import os
import re
from typing import List, Dict, Optional


class SimpleKnowledgeRetriever:
    def __init__(self, knowledge_file: str = None):
        if knowledge_file is None:
            knowledge_file = os.path.join(os.path.dirname(__file__), "knowledge_base.json")

        self.knowledge_file = knowledge_file
        self.knowledge_base = self._load_knowledge()

    def _load_knowledge(self) -> List[Dict]:
        """加载知识库"""
        default_knowledge = [
            {
                "topic": "人工智能",
                "content": "AI发展应该关注伦理问题，避免技术滥用",
                "source": "AI伦理指南",
                "keywords": ["AI", "伦理", "技术", "滥用"]
            },
            {
                "topic": "教育",
                "content": "个性化学习可以提高学习效率，但也可能加剧教育不平等",
                "source": "教育研究报告",
                "keywords": ["教育", "学习", "个性化", "不平等"]
            },
            {
                "topic": "环境保护",
                "content": "碳中和技术需要经济可行性和社会接受度的平衡",
                "source": "环境政策研究",
                "keywords": ["环境", "碳中和", "经济", "社会"]
            },
            {
                "topic": "科技发展",
                "content": "技术创新应该服务于人类福祉，避免技术异化",
                "source": "科技哲学",
                "keywords": ["科技", "创新", "人类", "福祉"]
            },
            {
                "topic": "社交媒体",
                "content": "算法推荐在提供便利的同时，也可能强化信息茧房效应",
                "source": "传播学研究",
                "keywords": ["社交", "媒体", "算法", "信息茧房"]
            },
            {
                "topic": "经济发展",
                "content": "可持续经济发展需要平衡增长与环境保护",
                "source": "经济学原理",
                "keywords": ["经济", "发展", "可持续", "环境"]
            }
        ]

        try:
            if os.path.exists(self.knowledge_file):
                with open(self.knowledge_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                # 创建默认知识库
                with open(self.knowledge_file, 'w', encoding='utf-8') as f:
                    json.dump(default_knowledge, f, ensure_ascii=False, indent=2)
                return default_knowledge
        except Exception as e:
            print(f"加载知识库失败: {e}")
            return default_knowledge

    def retrieve(self, query: str, topic: Optional[str] = None, top_k: int = 3) -> List[str]:
        """检索相关知识 - 基于关键词匹配"""
        results = []

        # 提取查询中的关键词
        query_keywords = self._extract_keywords(query)

        for item in self.knowledge_base:
            score = 0

            # 检查话题匹配
            if topic and topic in item["topic"]:
                score += 3

            # 检查内容关键词匹配
            content_lower = item["content"].lower()
            for keyword in query_keywords:
                if keyword in content_lower:
                    score += 2

            # 检查预定义关键词匹配
            if "keywords" in item:
                for keyword in item["keywords"]:
                    if keyword.lower() in query.lower():
                        score += 1

            if score > 0:
                results.append((score, item))

        # 按分数排序
        results.sort(key=lambda x: x[0], reverse=True)

        # 返回格式化结果
        formatted_results = []
        for score, item in results[:top_k]:
            formatted_results.append(f"{item['content']} (来源: {item['source']})")

        return formatted_results

    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 去除标点符号
        text_clean = re.sub(r'[^\w\s]', ' ', text.lower())
        # 分割单词
        words = text_clean.split()
        # 过滤短词
        keywords = [word for word in words if len(word) > 2]
        return keywords

    def add_knowledge(self, topic: str, content: str, source: str = "用户输入"):
        """添加新知识"""
        new_item = {
            "topic": topic,
            "content": content,
            "source": source,
            "keywords": self._extract_keywords(content)
        }
        self.knowledge_base.append(new_item)
        self._save_knowledge()

    def _save_knowledge(self):
        """保存知识库"""
        try:
            with open(self.knowledge_file, 'w', encoding='utf-8') as f:
                json.dump(self.knowledge_base, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存知识库失败: {e}")