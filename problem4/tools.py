from pathlib import Path
import re
import subprocess

def read_file(path:str,start_line:int = 1,end_line:int | None = None)->str:
    with open(path,encoding="utf-8") as f:
        lines = f.readlines()[start_line-1:end_line]
        return "".join(f"{i}:{line}" for i,line in enumerate(lines,start=start_line))
        

def edit_file(path:str,old_text:str,new_text:str)->str:
    content = Path(path).read_text(encoding="utf-8")
    count = content.count(old_text)
    if count == 0:
        return "未在文件中找到 old_text"
    if count > 1:
        return "old_text在文件中不唯一，请提供更多上下文以确保唯一"

    Path(path).write_text(content.replace(old_text,new_text,1),encoding="utf-8")
    return f"已修改{path}"

def list_files(path:str = ".",pattern:str = "*") -> str:
    '''列出指定路径下所有文件，pattern为样式，用于按正则表达式搜索文件'''
    root = Path(path)

    IGNORE_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
    results = []
    for item in root.glob(pattern):
        # 判断路径中是否包含黑名单文件夹
        if any(part in IGNORE_DIRS for part in item.parts):
            continue
        # 转成相对路径返回
        relative_path = item.relative_to(root)
        results.append(str(relative_path))

    return "\n".join(results)

def write_file(path:str = ".",content:str = "") -> str:
    target_file = Path(path)
    # 写入（自动新建）目标文件
    target_file.write_text(content,encoding="utf-8")
    return f"已写入{path}"

def grep(search_content:str) -> str:
    '''在工作目录内按正则搜索，返回文件路径、行号和匹配行'''
    regex = re.compile(search_content)
    results = []
    for current_file_path in Path(".").glob("**/*"):
        if not current_file_path.is_file():
            # 遇到文件夹时
            continue
        try:
            with open(current_file_path,encoding="utf-8") as current_file:
                lines = current_file.readlines()
                # 找到文件中符合内容的行
                for i,line in enumerate(lines):
                    if regex.search(line):
                        results.append(f"{current_file_path}:{i}:{line}")
        except UnicodeDecodeError:
            # 遇到二进制文件时
            continue
    return "".join(results)

def run_shell(command:str,timeout:int = 60)->str:
    '''执行 shell 命令，有超时（默认 60s），返回 exit code、stdout、stderr'''
    try:
        result=subprocess.run(command,shell=True,capture_output=True,text=True,timeout=timeout)
        return (
            f"exit_code: {result.returncode}\n"
            f"stdout:\n{result.stdout}\n"
            f"stderr:\n{result.stderr}"
        )
    except subprocess.TimeoutExpired as e:
        return (
            f"错误：命令执行超过 {timeout} 秒已终止\n"
            f"stdout:\n{e.stdout or ''}\n"
            f"stderr:\n{e.stderr or ''}"
        )

TOOL_MAP = {
    "read_file": read_file,
    "edit_file": edit_file,
    "list_files": list_files,
    "write_file": write_file,
    "grep": grep,
    "run_shell": run_shell,
}

TOOLS = [{
    "type":"function",
    "function":{
        "name":"read_file",
        "description":"读取制定路径的文本文件内容",
        "parameters":{
            "type":"object",
            "properties":{
                "path":{"type":"string"},
                "start_line":{"type":"integer"},
                "end_line":{"type":"integer"}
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
},{
    "type":"function",
    "function":{
        "name":"list_files",
        "description":"列出指定路径下所有文件",
        "parameters":{
            "type":"object",
            "properties":{
                "path":{"type":"string"},
                "pattern":{"type":"string","description":"用于按正则表达式筛选文件"}
            },
            "required":[]
        }
    }
},{
    "type":"function",
    "function":{
        "name":"grep",
        "description":"在工作目录内按正则表达式搜索文本，返回文件路径、行号和匹配行",
        "parameters":{
            "type":"object",
            "properties":{
                "search_content":{"type":"string","description":"要搜索的正则表达式"}
            },
            "required":["search_content"]
        }
    }
},{
    "type":"function",
    "function":{
        "name":"run_shell",
        "description":"执行 shell 命令，有超时（默认 60s），返回 exit code、stdout 和 stderr",
        "parameters":{
            "type":"object",
            "properties":{
                "command":{"type":"string","description":"要执行的 shell 命令"},
                "timeout":{"type":"integer","description":"超时时间（秒），默认为 60"}
            },
            "required":["command"]
        }
    }
}]

def run_tool(name:str,arguments:dict) -> str:
    func = TOOL_MAP.get(name)
    if func is None:
        return f"错误：工具{name}不存在"
    try:
        return func(**arguments)
    except Exception as e:
        return f"工具执行报错：{e}"