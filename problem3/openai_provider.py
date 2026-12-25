from collections.abc import AsyncIterator

from openai import AsyncOpenAI

from events import MessageDone, StreamEvent, TextDelta, ToolCallReady
from message import Message, ToolResultBlock, ToolUseBlock
from tools import ToolSpec

def to_openai_messages(messages:list[Message])->list[dict]:
    result:list[dict]=[]
    for msg in messages:
        # 如果当前message里存储的是工具调用结果，则针对性处理
        if(isinstance(msg.blocks[0],ToolResultBlock)):
            for block in msg.blocks:
                result.append({
                    "role": "tool",
                    "tool_call_id":block.call_id,
                    "content":block.content
                })
        # 如果当前message存储工具调用请求和对话内容
        else:
            item:dict = {
                "role":msg.role,
                "content":msg.text
            }
            calls = [block for block in msg.blocks if isinstance(block,ToolUseBlock)]
            if calls:
                item["tool_calls"] = [
                    {
                        "id":c.call_id,
                        "type":"function",
                        "function":{"name":c.name,
                        "arguments":c.raw_arguments}
                    }for c in calls
                ]
            result.append(item)
    return result

class OpenAIProvider:
    def __init__(self,api_key:str,base_url:str,model:str):
        self.client = AsyncOpenAI(api_key=api_key,base_url=base_url)
        self.model = model
    
    async def stream(self,messages:list[Message],tools:list[ToolSpec]) -> AsyncIterator[StreamEvent]:
        """ 接收历史记录messages和工具说明tools """
        openai_tools = [{
            "type":"function",
            "function":{"name":t.name,"description":t.description,"parameters":t.input_schema}
            }for t in tools]
        response = await self.client.chat.completions.create(model = self.model,messages = to_openai_messages(messages),tools=openai_tools or None)
        msg = response.choices[0].message
        if msg.content:
            yield TextDelta(text=msg.content)
        for tc in msg.tool_calls or []:
            yield ToolCallReady(call=ToolUseBlock(call_id=tc.id,name=tc.function.name,raw_arguments=tc.function.arguments))
        yield MessageDone(finish_reason=response.choices[0].finish_reason)