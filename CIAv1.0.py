import pandas as pd


bom = pd.read_csv("C:\\My Trainings\\CIA\\BOM.csv")
#records = bom.to_dict(orient="records")
print(bom.shape)
records = bom.to_markdown(index=False)

from ollama import chat
print("Analyzing BOM...")
prompt = f"""
Analyze this BOM.

{records}

Identify:
1. Expensive components
2. Single-source suppliers
3. High quantity parts
4. Components suitable for alternate sourcing.
"""
response = chat(
    model="qwen3:4b",
    messages=[
        {
            "role":"user",
            "content":prompt
        }
    ]
)
print("Analysis complete. Here are the results:*******************")
print(response["message"]["content"])
