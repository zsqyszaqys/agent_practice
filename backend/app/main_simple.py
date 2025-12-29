# backend/app/main_simple.py
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime
import os
from dotenv import load_dotenv

from app.agents.debate_agent_simple import SimpleDebateAgent

load_dotenv()

app = FastAPI(title="建设性对抗辩论AI Agent - 简化版", version="1.0.0")

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 数据模型
class DebateRequest(BaseModel):
    user_id: Optional[str] = "default_user"
    user_message: str
    topic: Optional[str] = None
    history: Optional[List[dict]] = None


class DebateResponse(BaseModel):
    ai_response: str
    strategy_used: str
    emotion_level: float
    should_retreat: bool
    debate_id: str
    timestamp: str


# 全局Agent实例
debate_agent = SimpleDebateAgent()


@app.post("/api/debate", response_model=DebateResponse)
async def debate_endpoint(request: DebateRequest):
    """处理辩论请求"""
    try:
        response_data = debate_agent.process_debate(
            user_id=request.user_id or "default_user",
            user_message=request.user_message,
            topic=request.topic,
            history=request.history or []
        )

        return DebateResponse(
            ai_response=response_data["ai_response"],
            strategy_used=response_data["strategy_used"],
            emotion_level=response_data["emotion_level"],
            should_retreat=response_data["should_retreat"],
            debate_id=response_data["debate_id"],
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/topics")
async def get_topics():
    """获取可用辩论话题"""
    topics = ["人工智能", "教育", "环境保护", "科技发展", "社交媒体", "经济发展", "医疗健康"]
    return {"topics": topics}


@app.get("/api/strategies")
async def get_strategies():
    """获取可用的辩论策略"""
    strategies = ["苏格拉底式提问", "提出反方观点", "视角转换", "默认对话"]
    return {"strategies": strategies}


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "建设性对抗辩论AI Agent API",
        "version": "1.0.0",
        "endpoints": {
            "/api/debate": "POST - 进行辩论",
            "/api/topics": "GET - 获取话题列表",
            "/api/strategies": "GET - 获取策略列表",
            "/docs": "API文档"
        }
    }


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main_simple:app", host="0.0.0.0", port=port, reload=True)