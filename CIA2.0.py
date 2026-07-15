import pandas as pd


bom = pd.read_csv("C:\\My Trainings\\CIA\\BOM.csv")
#records = bom.to_dict(orient="records")
print(bom.shape)
records = bom.to_markdown(index=False)
import time
import pandas as pd
from ollama import chat

print("=" * 80)
print("Component Intelligence Agent (CIA)")
print("=" * 80)

# --------------------------------------------------
# Read BOM
# --------------------------------------------------

print("\n[1] Reading BOM...")

start = time.time()

bom = pd.read_csv(r"C:\My Trainings\CIA\BOM.csv")

elapsed = time.time() - start

print(f"✓ BOM loaded in {elapsed:.2f} seconds")
print(f"Rows    : {bom.shape[0]}")
print(f"Columns : {bom.shape[1]}")

print("\nColumns:")
print(bom.columns.tolist())

print("\nSample BOM:")
print(bom.head())

# --------------------------------------------------
# Prepare Records
# --------------------------------------------------

print("\n[2] Preparing data for LLM...")

records = bom.head(20).to_string(index=False)

print(f"Characters being sent : {len(records)}")
print(f"Approx Tokens         : {len(records)//4}")

print("\nPreview:")
print(records[:1000])

# --------------------------------------------------
# Build Prompt
# --------------------------------------------------

print("\n[3] Building Prompt...")

prompt = f"""
You are a Senior Procurement Engineer for an Automotive EMS company.

Below is a Bill of Materials.

{records}

Analyze ONLY the BOM shown.

Provide

1. Top expensive components
2. Supplier risks
3. High quantity parts
4. Alternate sourcing opportunities
5. Executive Summary

Do not invent data.
"""

print("Prompt built successfully")

print(f"Prompt Length : {len(prompt)} characters")

print("\nPrompt Preview")
print("-" * 80)
print(prompt[:1500])
print("-" * 80)

# --------------------------------------------------
# Call Ollama
# --------------------------------------------------

print("\n[4] Sending Prompt to Ollama...")

start = time.time()

response = chat(
    model="qwen3:4b",
    messages=[
        {
            "role": "user",
            "content": prompt
        }
    ]
)

elapsed = time.time() - start

print(f"✓ Response received in {elapsed:.2f} seconds")

# --------------------------------------------------
# Display Response
# --------------------------------------------------

print("\n[5] Model Response")
print("=" * 80)

print(response.message.content)

print("=" * 80)
print("CIA Completed Successfully")
print("=" * 80)
print("Analysis complete. Here are the results:*******************")
