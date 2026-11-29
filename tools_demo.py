from dotenv import load_dotenv
from google import genai
from google.genai import types
from datetime import datetime
from zoneinfo import ZoneInfo 

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

def get_current_time(timezone: str) -> str:
    now = datetime.now(ZoneInfo(timezone))
    return now.strftime("%Y-%m-%d %I:%M %p")

get_time_tool = types.FunctionDeclaration(
    name="get_current_time",
    description="Get the current date and time in a time zone. Use when the user asks what time or date it is somewhere.",
    parameters={
        "type": "object",
        "properties": {
            "timezone": {
                "type": "string",
                "description": "IANA time zone name, for example Asia/Manila or Asia/Bangkok",
            }
        },
        "required": ["timezone"],
    },
)

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[get_time_tool])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

messages = [{"role": "user", "parts": [{"text": "What time is it in Japan?"}]}]

response = client.models.generate_content(model=MODEL, contents=messages, config=config)


if response.function_calls:
    # Gemini wants a tool
    call = response.function_calls[0]
    print("Gemini wants:", call.name, call.args)

    # Run the tool ourselves
    result = get_current_time(**call.args)
    print("Tool result:", result)

    # Send Gemini its own request AND our result
    messages.append(response.candidates[0].content)
    messages.append(types.Content(
        role="user",
        parts=[types.Part.from_function_response(
            name=call.name,
            response={"result": result},
        )],
    ))

    # Ask again, now with the result included
    final = client.models.generate_content(model=MODEL, contents=messages, config=config)
    print("Gemini:", final.text)
else:
    # No tool needed, Gemini already answered
    print("Gemini:", response.text)