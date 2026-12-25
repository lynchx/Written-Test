from typing import Any
from  pydantic import BaseModel
from pathlib import Path

class ToolSpec(BaseModel):
    """工具说明书:name:"read_file",description:"读文件",
    input_schema:{"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}"""
    name:str
    description:str
    input_schema:dict[str,Any] # 工具所需输入（大纲）。例: {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}
class BaseTool:
    name:str
    description:str
    args:type[BaseModel]
    def spec(self) -> ToolSpec:
        return ToolSpec(
            name = self.name,
            description = self.description,
            input_schema = self.args.model_json_schema()
        )
    async def run(self,arguments):
        ...
class ToolRegistry:
    def __init__(self):
        self._tools:dict[str,BaseTool] = {}
    def register(self,tool:BaseTool) -> None:
        self._tools[tool.name] = tool
    def get(self,name:str) -> BaseTool | None:
        return self._tools.get(name)
    def specs(self) -> list[ToolSpec]:
        return [t.spec() for t in self._tools.values()]

class ReadFileArgs(BaseModel):
    path:str

class ReadFileTool(BaseTool):
    name:str = "read_file"
    description:str = "读取文本文件"
    args = ReadFileArgs # 准备传入run的参数
    async def run(self,arguments:ReadFileArgs) -> str:
        return Path(arguments.path).read_text(encoding="utf-8")