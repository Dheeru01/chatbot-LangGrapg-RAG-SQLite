from app.agent import Agent


def main():
    print("🤖 Gemini Web-RAG MCP Bot")
    print("Type 'exit' to quit\n")

    agent = Agent()

    while True:
        user_input = input("You: ").strip()

        if user_input.lower() in {"exit", "quit"}:
            print("Goodbye 👋")
            break

        if not user_input:
            print("Bot: Please enter a question.\n")
            continue

        print("\nBot: ", end="", flush=True)

        # STREAMING RESPONSE
        for token in agent.chat_stream(user_input):
            print(token, end="", flush=True)

        print("\n")  # newline after response


if __name__ == "__main__":
    main()
