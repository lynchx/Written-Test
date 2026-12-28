尝试手搓一版

# 问题：
- 命名不合理
``` python
class ReadFileTool(BaseTool):
    name:str = "read_file"
    description:str = "读取文本文件"
    args = ReadFileArgs # 准备传入run的参数
    async def run(self,arguments:ReadFileArgs) -> str:
        return Path(arguments.path).read_text(encoding="utf-8")
```
这里原本的args为args_model，不易读

- demo版不考虑工具调用可能有多个字段而非简单的字符拼接
- [Errno 2] No such file or directory: 'problem3/events.py'。终端换个工作目录程序就不能用了
- 没有注释的话需要经常打断节奏来回忆，甚至为了快速开发还得求助AI。可以借助详尽的注释解决这个问题
- gitignore不会自动配置，导致chat.json占用大量存储
- config.json里存有key，之前没有放进.gitignore就直接进行了commit。所以所有的密钥在项目构建之初就应该放到独立文件中并免去Git跟踪