from collections.abc import AsyncIterator
from typing import Protocol
from message import Message
from events import MessageDone,StreamEvent,TextDelta
from tools import ToolSpec
class BaseProvider(Protocol):
    def stream(
        self,
        messages:list[Message],
        tools:list[ToolSpec]
    ) -> AsyncIterator[StreamEvent]:
        ...

class MockProvider:
    async def stream(
        self,
        messages:list[Message],
    ) -> AsyncIterator[StreamEvent]:
        yield TextDelta(text = "你好，")
        yield TextDelta(text = "我是极简Agent！")
        yield MessageDone(finish_reason = "stop")
