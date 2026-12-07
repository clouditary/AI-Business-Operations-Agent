import os 
from groq import AsyncGroq
from dotenv import load_dotenv
import json
from app.tools.calculator  import calculator

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing in .env")

if not MODEL:
    raise ValueError(" GROQ_MODEL is missing in .env")

client = AsyncGroq(api_key=api_key)


tools =[
    {
        "type":"function",
        "function": {
            "name":"calculator",
            "description":"perform basic mathematical calculation",
            "parameters": {
                "type":"object",
                "properties": {
                    "a": {
                        "type":"number",
                        "description": "First number"
                    },
                    "b":{
                        "type":"number",
                        "description": "Second number"
                    },

                    "operation":{
                        "type": "string",
                        "enum": [
                            "add",
                            "subtract",
                            "multiply",
                            "divide"
                        ]
                    }
                },
                "required": ["a", "b", "operation"],
                "additionalProperties": False
            }
        }
    }
]

async def generate_response(message:str):

    messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful AI business assistant. "
                    "Give clear, accurate, and professional answers."
                ),
            },
            {
                "role": "user",
                "content": message,
            }
        ]
        
    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
        tool_choice="auto",
    )

    assistant_message = response.choices[0].message

    if assistant_message.tool_calls:
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)

            if function_name == "calculator":
                result = calculator(**arguments)
            else:
                raise ValueError("unknown tool")

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": str(result),
                }
            )

        final_response = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
        )

        return final_response.choices[0].message.content or ""

    return assistant_message.content or ""