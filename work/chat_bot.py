# Imports
from groq import Groq

# Read API key
API_KEY_PATH = r"C:\Users\user\Desktop\Shailendra-AI\work\key_vault\groq\api.key"

with open(API_KEY_PATH, "r", encoding="utf-8") as key_file:
    groq_api_key = key_file.read().strip()

# Initialize Groq client
client = Groq(api_key=groq_api_key)

# Select model
MODEL_NAME = "openai/gpt-oss-20b"

# Chat function
def chat():
    print("Welcome! Type 'exit', 'quit', or 'end' to stop the chatbot.")

    # Conversation history
    conversation_history = [
        {"role": "system", "content": "You are a helpful and concise AI assistant."}
    ]

    while True:
        user_input = input("\nYou: ").strip()

        if not user_input:
            continue

        if user_input.lower() in {"exit", "quit", "end"}:
            print("Goodbye!")
            break

        conversation_history.append({"role": "user", "content": user_input})

        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=conversation_history,
                max_tokens=500,
                temperature=0.3,
            )

            assistant_output = response.choices[0].message.content
            print(f"\nAssistant: {assistant_output}")

            conversation_history.append(
                {"role": "assistant", "content": assistant_output}
            )

        except Exception as error:
            print(f"\nError: {error}")
            conversation_history.pop()


# run the chatbot
if __name__ == "__main__":
    chat()