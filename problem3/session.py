from pathlib import Path
from message import Message
class SessionStore:
    def __init__(self,path:str|Path):
        self.path = Path(path)
    def append(self,message:Message)->None:
        with open(self.path,"a",encoding="utf-8") as f:
            f.write(message.model_dump_json() + "\n")
    def load(self)->list[Message]:
        if not self.path.exists():
            return []
        messages:list[Message] = []
        with open(self.path,"r",encoding="utf-8") as f:
            for line in f:
                if(line.strip()):
                    messages.append(Message.model_validate_json(line))
        return messages