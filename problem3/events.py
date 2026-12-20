from typing import Literal
from pydantic import BaseModel
from message import ToolUseBlock
class TextDelta(BaseModel):
    type:Literal["text_delta"] = "text_delta"
    text:str
class ToolCallReady(BaseModel):
    type:Literal["tool_call_ready"] = "tool_call_ready"
    call:ToolUseBlock
class MessageDone(BaseModel):
    type:Literal["message_done"] = "message_done"
    finish_reason:str | None = None
StreamEvent = TextDelta | ToolCallReady | MessageDone