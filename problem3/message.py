from typing import Literal
from pydantic import BaseModel
class TextBlock(BaseModel):
    type:Literal["text"] = "text"
    text:str
class ToolUseBlock(BaseModel):
    type:Literal["tool_use"] = "tool_use"
    call_id:str
    name:str
    raw_arguments:str
class ToolResultBlock(BaseModel):
    type:Literal["tool_result"] = "tool_result"
    call_id:str
    name:str
    content:str
    is_error:bool = False

class Message(BaseModel):
    role:Literal["system","user","assistant"]
    blocks:list[TextBlock | ToolUseBlock | ToolResultBlock]
    @property
    def text(self) -> str:
        parts = []
        for block in self.blocks:
            if isinstance(block,TextBlock):
                parts.append(block.text)
        return "".join(parts)