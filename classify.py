from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client()
MODEL = "gemini-3.5-flash-lite"

messages = [
    "I was charged twice this month, please fix it now!",
    "The app crashes every time I open it.",
    "What are your office hours?",
    "My internet is down and I have a client call in 10 minutes!!",
    "Hi!",
]

classify_tool = types.FunctionDeclaration(
    name="classify_message",
    description="Classify a customer message.",
    parameters={
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["billing", "technical", "general"],
                "description": "The type of request",
            },
            "urgent": {
                "type": "boolean",
                "description": "True only if the customer mentions a deadline, says they need help right now, or cannot work at all. Otherwise False.",
            },
        },
        "required": ["category", "urgent"],
    },
)

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[classify_tool])],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    tool_config=types.ToolConfig(
        function_calling_config=types.FunctionCallingConfig(
            mode="ANY",
            allowed_function_names=["classify_message"],
        )
    ),
)

def classify(text):
    response = client.models.generate_content(model=MODEL, contents=text, config=config)
    return response.function_calls[0].args

for msg in messages:
    result = classify(msg)
    print(f"{msg}\n -> {result}\n")