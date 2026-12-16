import os

from groq import Groq

from config import MODEL
from tools import TOOLS, run_tool

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))


def get_reply(messages):
    """Get the assistant's reply, running any tools it asks for.

    New messages (tool calls, tool results, reply) are added to `messages`.
    """
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
        )
        msg = response.choices[0].message

        if not msg.tool_calls:
            messages.append({"role": "assistant", "content": msg.content})
            return msg.content

        messages.append(msg.model_dump(exclude_none=True))
        for tool_call in msg.tool_calls:
            messages.append(run_tool(tool_call))
