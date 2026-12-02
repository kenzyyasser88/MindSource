from src.assistant import MindSourceAssistant

def main():
    print("\nMindSource - Grounded Medical Knowledge Assistant")
    print("Educational information only.")
    print("Type 'exit' to stop.\n")

    assistant = MindSourceAssistant()

    while True:
        question = input("Your question: ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        result = assistant.ask(question)

        print("\nAnswer:")
        print(result["answer"])

        if result["sources"]:
            print("\nSources:")

            for source in result["sources"]:
                print(
                    f"{source['label']} - "
                    f"{source['title']}"
                )
                print(source["url"])

        print("\n" + "-" * 60 + "\n")

if __name__ == "__main__":
    main()