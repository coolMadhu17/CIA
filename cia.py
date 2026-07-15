#from bom_reader import read_bom
from rag import retrieve_context
from prompts import build_prompt
from llm import analyze
from report import save_report
import pandas as pd

results = []

# -------------------------------------------------------
# Read BOM
# -------------------------------------------------------

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

bom_file = BASE_DIR / "BOM.csv"

bom = pd.read_csv(bom_file)


print(f"\nTotal Components : {len(bom)}\n")

# -------------------------------------------------------
# Analyze every component
# -------------------------------------------------------

for index, row in bom.iterrows():

    component = str(row["MPN"]).strip()

    print(f"[{index+1}/{len(bom)}] Analyzing : {component}")

    try:

        # -----------------------------------------
        # Retrieve relevant documents
        # -----------------------------------------

        metadata, context = retrieve_context(component)

        # Build Prompt
        # -----------------------------------------

        prompt = build_prompt(
            component=component,
            context=context,
            metadata=metadata
        )

        # -----------------------------------------
        # Call LLM
        # -----------------------------------------

        answer = analyze(prompt)

        # -----------------------------------------
        # Save Result
        # -----------------------------------------

        results.append({

            "Component": component,
            "Documents Retrieved": metadata.count("Document :"),
            "Analysis": answer


        })

        print(f"✓ Completed {component}")

    except Exception as ex:

        print(f"✗ Error : {component}")
        print(ex)

        results.append({

            "Component": component,
            "Documents Retrieved": 0,
            "Analysis": f"ERROR : {str(ex)}"

        })

# -------------------------------------------------------
# Save Report
# -------------------------------------------------------

save_report(results)

print("\nCompleted Successfully")