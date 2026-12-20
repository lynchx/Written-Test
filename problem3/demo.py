import asyncio
from message import Message,TextBlock
from provider import MockProvider
from events import MessageDone,TextDelta
from tools import ReadFileTool,ToolRegistry

async def main():
    provider = MockProvider()
    msg = Message(role="user",blocks=[TextBlock(text="你好")])
    reg = ToolRegistry()
    reg.register(ReadFileTool())
    print(reg.specs())
    async for event in provider.stream([msg]):
        if isinstance(event,TextDelta):
            print(event.text,end="",flush=True)
        elif isinstance(event,MessageDone):
            print()

asyncio.run(main())