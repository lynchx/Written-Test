import json
import os
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv

def read_file(path:str)->str:
    with open(path,encoding="utf-8") as f:
        return f.read()

def edit_file(path:str,old_text:str,new_text:str)->str:
    content = Path(path).read_text(encoding="utf-8")
    count = content.count(old_text)
    if count == 0:
        return "未在文件中找到 old_text"
    if count > 1:
        return "old_text在文件中不唯一，请提供更多上下文以确保唯一"

    Path(path).write_text(content.replace(old_text,new_text,1),encoding="utf-8")
    return f"已修改{path}"


def main():
    load_dotenv(Path(__file__).with_name(".env"))
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL")
    )

    tools = [{
                "type":"function",
                "function":{
                    "name":"read_file",
                    "description":"读取制定路径的文本文件内容",
                    "parameters":{
                        "type":"object",
                        "properties":{
                            "path":{"type":"string"}
                        },
                        "required":["path"]
                    }
                }
            },{
                "type":"function",
                "function":{
                    "name":"edit_file",
                    "description":"修改制定路径的文本文件内容",
                    "parameters":{
                        "type":"object",
                        "properties":{
                            "path":{"type":"string"},
                            "old_text":{"type":"string"},
                            "new_text":{"type":"string"}
                        },
                        "required":["path","old_text","new_text"]
                    }
                }
            }]
    messages = []
    while True:
        # 注入用户输入
        prompt = input().strip()
        if prompt == "/exit":
            break

        messages.append({
            "role":"user",
            "content":prompt
        })

        # 根据response做动作
        for _ in range(10):
            # 调用大模型
            response = client.chat.completions.create(
                model="deepseek-flash",
                messages=messages,
                tools=tools
            )
            messages.append(response.choices[0].message)
            # 根据回复做反应
            if response.choices[0].finish_reason == "tool_calls":
                tool_name = response.choices[0].message.tool_calls[0].function.name
                arguments = json.loads(response.choices[0].message.tool_calls[0].function.arguments)

                if(tool_name == "read_file"):
                    # 调用工具
                    file_content = read_file(arguments["path"])
                    # 记录调用结果
                    toolcall_id = response.choices[0].message.tool_calls[0].id
                    messages.append({
                        "role":"tool",
                        "tool_call_id":toolcall_id,
                        "content":file_content
                    })
                    print(file_content)
                elif(tool_name == "edit_file"):
                    # 调用工具
                    result = edit_file(arguments["path"],arguments["old_text"],arguments["new_text"])
                    # 记录调用结果
                    toolcall_id = response.choices[0].message.tool_calls[0].id
                    messages.append({
                        "role":"tool",
                        "tool_call_id":toolcall_id,
                        "content":result
                    })
                    print(result)
            elif response.choices[0].finish_reason == "stop":
                # 记录普通字符
                messages.append({
                    "role":"assistant",
                    "content":response.choices[0].message.content
                })
                print(response.choices[0].message.content)
                # 模型认为执行完成，小循环出口。
                break

        

        
    
        
main()