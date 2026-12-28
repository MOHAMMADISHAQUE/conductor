from src.client import get_client

from src.tools import TOOLS, execute_tools

from src.prompts import SYSTEM_PROMPT



def run(question, max_steps=10):
    client = get_client()
    messages = [
        {
            "role": "user",
            "content": question
        }
    ]
    for step in range(max_steps):
        response = client.messages.create(
            model="claude-opus-5-5",
            max_tokens=16000,
            tools=TOOLS,
            messages=messages,
            system=SYSTEM_PROMPT,
        )
        if response.stop_reason == "end_turn":
            return next (b.text for b in response.content if b.type == "text")
    
     
        messages.append({"role":"assistant", "content": response.content})
        result = []
        for block in response.content:
            if block.type == "tool_use":
                output = execute_tools(block.name, block.input)
                print(f"[{step}] {block.name}({block.input})")
                result.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": output,
                })
        messages.append(
            {
                "role":"user",
                "content":result
            }
        )
    return "hit step limit"
                
            