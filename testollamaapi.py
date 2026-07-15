from ollama import chat

print("Connecting...")

response = chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": "Say hello.what is 2 X 3-4?"
        }
    ]
)

print(response.message.content)