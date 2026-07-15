from ollama import Client

client = Client(
    host="http://host.docker.internal:11434"
)

def analyze(prompt):
    print(f"Calling LLM with prompt : {prompt[:50]} ...")
    response = client.chat(
        model="Deepseek-R1:8b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return response["message"]["content"]