from provider import BaseProvider
from tools import ToolRegistry
from events import TextDelta, ToolCallReady
from message import Message, TextBlock, ToolResultBlock, ToolUseBlock
from session import SessionStore

class AgentRunner:
    def __init__(
        self,
        provider:BaseProvider,
        registry:ToolRegistry,
        max_steps:int = 10,
        session:SessionStore | None = None
    ):
        self.provider = provider
        self.registry = registry
        self.max_steps = max_steps
        self.session = session
        self.history:list[Message] = session.load() if session is not None else []
        
    # 把所有Message从内存存入到硬盘
    def _record(self,message:Message) -> None:
        self.history.append(message)
        if self.session is not None:
            self.session.append(message)
        
    # 获取模型输出
    async def _ask_model(self) -> Message:
        text_parts:list[str] = []
        tool_calls:list[ToolUseBlock] = []
        # 根据收到的事件来在内存中组装数据
        async for event in self.provider.stream(self.history,self.registry.specs()):
            if isinstance(event,TextDelta):
                text_parts.append(event.text)
                # TODO 此处可添加cli输出效果
            elif isinstance(event,ToolCallReady):
                tool_calls.append(event.call)
            
        # 将组装好的数据组装到blocks中
        blocks:list[TextBlock | ToolUseBlock] = []
        if (text_parts):
            blocks.append(TextBlock(text="".join(text_parts)))
        
        blocks.extend(tool_calls)
        return Message(role = "assistant",blocks = blocks)
    

    async def _run_tool(self,call:ToolUseBlock) -> ToolResultBlock:
        tool = self.registry.get(call.name)
        # 容错：防止工具不存在
        if tool is None:
            return ToolResultBlock(call_id = call.call_id,name = call.name,content="工具不存在",is_error = True)
        # 调用工具
        try:
            args = tool.args.model_validate_json(call.raw_arguments)
            output = await tool.run(args)
            return ToolResultBlock(call_id=call.call_id,name=call.name,content=output)
        except Exception as e:
            return ToolResultBlock(call_id=call.call_id,name=call.name,content=str(e),is_error=True)
    
    async def run_turn(self,prompt:str) -> str:
        # 把用户输入以TextBlock格式构造出Message然后加入到历史记录中
        self._record(Message(role="user",blocks=[TextBlock(text=prompt)]))
        for _ in range(self.max_steps):
            # 获取模型的Message输出
            assistant = await self._ask_model()
            self._record(assistant)
            calls = [b for b in assistant.blocks if isinstance(b,ToolUseBlock)]
            if not calls:
                return assistant.text
            results:list[ToolResultBlock] = []
            for call in calls:
                result = await self._run_tool(call)
                results.append(result)
            self._record(Message(role="user",blocks=results))
        return "达到最大步数"