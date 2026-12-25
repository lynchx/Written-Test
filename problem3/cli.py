import asyncio
import os

from pathlib import Path
from pydantic import BaseModel

from loop import AgentRunner
from openai_provider import OpenAIProvider
from session import SessionStore
from tools import ReadFileTool, ToolRegistry

class Config(BaseModel):
    api_key: str
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-flash"

async def main():
    cfg = Config.model_validate_json(Path("problem3/config.json").read_text(encoding="utf-8"))

    provider = OpenAIProvider(api_key=cfg.api_key,base_url=cfg.base_url,model=cfg.model)
    registry = ToolRegistry()
    registry.register(ReadFileTool())
    session = SessionStore("problem3/chat.json")
    agent = AgentRunner(provider=provider,registry=registry,session=session)

    while(True):
        prompt = input("\n你：").strip()
        if prompt:
            if "/exit"==(prompt):
                break
            answer = await agent.run_turn(prompt)
            print(f"\nAI:{answer}")
        continue

asyncio.run(main())