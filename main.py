from langchain_core.messages import HumanMessage

from src.graph import create_graph

# ANSI Colors for Terminal
GREEN = "\033[92m"
CYAN = "\033[96m"
RESET = "\033[0m"


def run_cli():
    print(f"{CYAN}=========================================={RESET}")
    print(f"{CYAN}   NOVELLA AI - Terminal Interface v1.0   {RESET}")
    print(f"{CYAN}   Type 'q' or 'exit' to quit.            {RESET}")
    print(f"{CYAN}=========================================={RESET}")

    app = create_graph()

    config = {"configurable": {"thread_id": "cli_session_1"}}

    while True:
        try:
            user_input = input(f"\n{GREEN}You: {RESET}")
            if user_input.lower() in ["q", "exit", "quit"]:
                print("\nGoodbye! Happy reading.")
                break

            if not user_input.strip():
                continue

            print(f"{CYAN}Novella is thinking...{RESET}")

            input_message = HumanMessage(content=user_input)

            final_state = app.invoke({"messages": [input_message]}, config=config)

            last_msg = final_state["messages"][-1]

            print(f"\n{CYAN}Novella:{RESET}")
            print(last_msg.content)

        except Exception as e:
            print(f"\n[ERROR] An error occurred: {e}")
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break


if __name__ == "__main__":
    run_cli()
