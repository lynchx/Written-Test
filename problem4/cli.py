import json
import os
import sys
import tools
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS,run_tool


def main():
    args = sys.argv[1:] # 只有 --yes 一种可能
    load_dotenv(Path(__file__).with_name(".env"))
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL")
    )
    tools.AUTO_YES = "--yes" in args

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
        max_single_round = int(os.getenv("MAX_SINGLE_ROUND"))
        for _ in range(max_single_round):
            # 调用大模型
            response = client.chat.completions.create(
                model="deepseek-flash",
                messages=messages,
                tools=TOOLS
            )
            # 暂存response中常用的部分
            message = response.choices[0].message
            messages.append(message)
            # 根据回复做反应
            if response.choices[0].finish_reason == "tool_calls":
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    toolcall_id = tool_call.id

                    # 将工具调用请求交给tools.py执行
                    result = run_tool(tool_name,arguments)
                    # 将执行结果添加到历史记录中
                    messages.append({
                        "role":"tool",
                        "tool_call_id":toolcall_id,
                        "content":result
                    })
                    print(result)
            elif response.choices[0].finish_reason == "stop":
                print(message.content)
                # 模型认为执行完成，小循环出口。
                break
        else:
            # 如果不是因为完成而退出
            notice = f"由于当前问题的回答超过了{max_single_round}轮所以终止"
            messages.append({
                "role":"system",
                "content":notice
            })
            print(notice)

main()