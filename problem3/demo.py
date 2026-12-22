import asyncio
from collections.abc import AsyncIterator
from events import MessageDone, StreamEvent, TextDelta, ToolCallReady
from loop import AgentRunner
from message import Message, ToolResultBlock, ToolUseBlock
from tools import ReadFileTool, ToolRegistry
from session import SessionStore
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class FakeAgentProvider:
    async def stream(self,messages:list[Message]) -> AsyncIterator[StreamEvent]:
        # 取出对话历史最后一条消息的第一个块
        last_block = messages[-1].blocks[0]
        # 第一轮：先调工具
        if not isinstance(last_block,ToolResultBlock):
            yield ToolCallReady(call=ToolUseBlock(call_id="1",name="read_file",raw_arguments=json.dumps({"path":str(BASE_DIR/"events.py")})))
            yield MessageDone(finish_reason="tool_calls")
        # 第二轮：读工具返回结果
        else:
            yield TextDelta(text=f"读到文件内容了：\n{last_block.content}")
            yield MessageDone(finish_reason="stop")

async def main():
    # 注册所有工具
    reg = ToolRegistry()
    reg.register(ReadFileTool())
    agent = AgentRunner(
        provider = FakeAgentProvider(),
        registry=reg,
        session=SessionStore(BASE_DIR/"chat.jsonl"))
    answer = await agent.run_turn("帮我读 events.py")
    print(answer)

asyncio.run(main())