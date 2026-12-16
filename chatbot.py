from config import SYSTEM_PROMPT
from llm import get_reply


def show_history(messages):
    for msg in messages:
        # Skip the system prompt, tool results and tool-call requests.
        if msg["role"] in ("user", "assistant") and msg.get("content"):
            print(f"{msg['role'].capitalize()}: {msg['content']}")


def main():
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        user_text = input("You: ").strip()
        command = user_text.lower()

        if command == "exit":
            break
        if command == "history":
            show_history(messages)
            continue

        messages.append({"role": "user", "content": user_text})
        print("Assistant:", get_reply(messages))

    print("Exiting the chat. Goodbye!")


if __name__ == "__main__":
    main()
