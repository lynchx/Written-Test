import json
import os
import sys
import tools
from pathlib import Path

from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS,run_tool


def main():
    args = sys.argv[1:] # 只处理 --yes 一种可能
    load_dotenv(Path(__file__).with_name(".env"))
    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url=os.getenv("DEEPSEEK_BASE_URL")
    )
    tools.AUTO_YES = "--yes" in args

    messages = []
    while True:
        # 记录本轮token用量
        total_in = 0
        total_out = 0

        # 注入用户输入
        prompt = input("\n\033[1;32m你 > \033[0m").strip()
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
            # 获取response中token计量的部分
            total_in += response.usage.prompt_tokens
            total_out += response.usage.completion_tokens
            # 暂存response中常用的部分
            message = response.choices[0].message
            messages.append(message.model_dump())
            # 根据回复做反应
            if response.choices[0].finish_reason == "tool_calls":
                for tool_call in message.tool_calls:
                    tool_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    toolcall_id = tool_call.id

                    # 将工具调用请求交给tools.py执行
                    print(f"\033[36m[工具调用] {tool_name}({arguments})\033[0m")
                    result = run_tool(tool_name,arguments)
                    # 将执行结果添加到历史记录中
                    messages.append({
                        "role":"tool",
                        "tool_call_id":toolcall_id,
                        "content":result
                    })
                    # 返回工具调用（工具名和主要参数）、工具结果摘要
                    print(f"\033[90m[工具结果] {result}\033[0m")
            elif response.choices[0].finish_reason == "stop":
                print(f"[模型回复] {message.content}")
                # 模型认为执行完成，小循环出口。
                break
        else:
            # 如果不是因为完成而退出
            notice = f"由于当前问题的回答超过了{max_single_round}轮所以终止"
            messages.append({
                "role":"system",
                "content":notice
            })
            print(f"\033[33m[系统] {notice}\033[0m")

        # 显示token用量
        print(f"\033[90m [Token用量] input={total_in},output={total_out} \033[0m")
    # messages存盘，直接覆盖目标文件
    path = Path("problem4/history.json")
    path.write_text(json.dumps(messages,ensure_ascii=False,indent=2),encoding="utf-8")

main()