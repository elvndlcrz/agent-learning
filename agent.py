from dotenv import load_dotenv
from google import genai
from google.genai import types
from datetime import datetime
from zoneinfo import ZoneInfo 

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

SYSTEM = """You are a helpful assistant with tools.
Only state facts that come from tool results or that you are certain of.
If your tools cannot answer a question, say so clearly instead of estimating.
If a tool returns an error, explain the problem to the user in plain words and suggest what they can do."""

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
    system_instruction=SYSTEM,
)

TOOL_FUNCTIONS = {
    "get_current_time": get_current_time,
}


def run_agent(user_input, max_steps=5):
    messages = [{"role": "user", "parts": [{"text": user_input}]}]

    for step in range(max_steps):
        response = client.models.generate_content(
            model=MODEL,
            contents=messages,
            config=config,
        )

        # 2. No tool requested -> this is the final answer
        if not response.function_calls:
            return response.text

        # 3. Save the model's tool request in the history
        messages.append(response.candidates[0].content)

        # 4. Run EVERY tool it asked for
        result_parts = []
        for call in response.function_calls:
            print(f" [step {step + 1}] calling {call.name}({call.args})")
            try:
                result = TOOL_FUNCTIONS[call.name](**call.args)
            except Exception as e:
                result = f"Error: {e}"
            result_parts.append(
                types.Part.from_function_response(
                    name=call.name,
                    response={"result": result}
                )
            )

        # 5. Send all results back, then loop again
        messages.append(types.Content(role="user", parts=result_parts))

    return "Stopped: reached the step limit."


question = input("You: ")
print("Gemini:", run_agent(question))