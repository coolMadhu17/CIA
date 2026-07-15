from pathlib import Path
import pandas as pd

from langchain_core.documents import Document
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma

# ----------------------------------------------------
# Configuration
# ----------------------------------------------------

DOCS_DIR = "docs"
CHROMA_DIR = "chroma_db"

embedding = OllamaEmbeddings(
    model="nomic-embed-text"
)

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100
)

documents = []

# ====================================================
# READ ALL PDF FILES
# ====================================================

for pdf in Path(DOCS_DIR).glob("*.pdf"):

    print(f"Loading PDF : {pdf.name}")

    loader = PyPDFLoader(str(pdf))
    docs = loader.load()

# ----------------------------------------
# Determine PDF document type
# ----------------------------------------

    pdf_name = pdf.name.lower()

    if "datasheet" in pdf_name:
        pdf_type = "Datasheet"

    elif "engineering" in pdf_name:
        pdf_type = "Engineering Note"

    elif "application" in pdf_name:
        pdf_type = "Application Note"

    elif "pcn" in pdf_name:
        pdf_type = "PCN"

    elif "bulletin" in pdf_name:
        pdf_type = "Supplier Bulletin"

    elif "guide" in pdf_name:
        pdf_type = "Design Guide"

    elif "manual" in pdf_name:
        pdf_type = "Technical Manual"

    else:
        pdf_type = "PDF"

# Extract component name from filename

    stem = Path(pdf.name).stem

    component_name = stem

    suffixes = [
        "_Datasheet",
         "_Engineering_Note",
         "_Application_Note",
         "_PCN",
         "_Design_Guide",
         "_Supplier_Bulletin"
        ]

    for suffix in suffixes:
        component_name = component_name.replace(suffix, "")



# ----------------------------------------
# Add metadata to every page
# ----------------------------------------

    for page_num, d in enumerate(docs, start=1):

            header = f"""
            Document Type : {pdf_type}
            Component : {component_name}
            Document : {pdf.name}
            Page : {page_num}

            """

            d.page_content = header + d.page_content

            
            d.metadata.update({

            "document_name": pdf.name,
            "document_type": pdf_type,
            "component": component_name,
            "page": page_num,
            "sheet": "",
            "source": "Knowledge Base",
            "confidence": 1.0,
            "title": stem,
            "keywords": f"{component_name} {pdf_type}"

        })

    documents.extend(docs)


# ====================================================
# READ ALL EXCEL FILES
# ====================================================

excel_files = list(Path(DOCS_DIR).glob("*.xlsx"))
excel_files += list(Path(DOCS_DIR).glob("*.xls"))

for excel in excel_files:

    print(f"Loading Excel : {excel.name}")

    sheets = pd.read_excel(
        excel,
        sheet_name=None,
        dtype=str
    )

    filename = excel.name.lower()

    # --------------------------------------------
    # Determine document type
    # --------------------------------------------

    if "inventory" in filename:
        doc_type = "Inventory"

    elif "bom" in filename:
        doc_type = "BOM"

    elif "supplier" in filename:
        doc_type = "Supplier Risk"

    elif "alternate" in filename:
        doc_type = "Approved Alternate"

    elif "lifecycle" in filename:
        doc_type = "Lifecycle"

    elif "cost" in filename:
        doc_type = "Cost History"

    elif "aml" in filename:
        doc_type = "AML"

    elif "avl" in filename:
        doc_type = "AVL"

    elif "po" in filename:
        doc_type = "Open Purchase Order"

    elif "pcn" in filename:
        doc_type = "PCN"

    else:
        doc_type = "Engineering Data"

    # --------------------------------------------
    # Read every sheet
    # --------------------------------------------

    for sheet_name, df in sheets.items():

        df = df.fillna("")

        for row_index, row in df.iterrows():

            # --------------------------------------------
            # Determine component
            # --------------------------------------------

            component = ""

            if "MPN" in df.columns:
                component = str(row["MPN"]).strip()

            elif "Part Number" in df.columns:
                component = str(row["Part Number"]).strip()

            # --------------------------------------------
            # Build engineering text
            # --------------------------------------------

            text = f"""
Document Type : {doc_type}

Document Name : {excel.name}

Worksheet : {sheet_name}

"""

            if component:
                text += f"\nPrimary Component : {component}\n\n"

            for col in df.columns:

                value = str(row[col]).strip()

                if value:
                    text += f"{col} : {value}\n"

            text += """

Engineering Context

Correlate this information with other retrieved documents such as

• Inventory

• Lifecycle Reports

• Supplier Risk

• Approved Alternates

• Cost History

• AML / AVL

• Open Purchase Orders

• Datasheets

• Engineering Notes

• Application Notes

• PCNs

Do not use this record in isolation.
"""

            # --------------------------------------------
            # Create document
            # --------------------------------------------

            documents.append(

                Document(

                    page_content=text,

                    metadata={

                        "document_name": excel.name,

                        "document_type": doc_type,

                        "component": component,

                        "sheet": sheet_name,

                        "page": row_index + 2,

                        "source": "ERP",

                        "confidence": 1.0,

                        "keywords": f"{component} {doc_type}"

                    }

                )

            )

print(f"\nLoaded {len(documents)} documents")



# ====================================================
# SPLIT INTO CHUNKS
# ====================================================

chunks = text_splitter.split_documents(documents)

for chunk in chunks:

    chunk.metadata.setdefault("document_name", "Unknown")
    chunk.metadata.setdefault("document_type", "Unknown")
    chunk.metadata.setdefault("sheet", "")
    chunk.metadata.setdefault("page", "")
    chunk.metadata.setdefault("source", "")
    chunk.metadata.setdefault("confidence", 1.0)

print(f"Created {len(chunks)} chunks")

# ====================================================
# CREATE VECTOR DATABASE
# ====================================================
import shutil

if Path(CHROMA_DIR).exists():
    shutil.rmtree(CHROMA_DIR)
db = Chroma.from_documents(

    documents=chunks,

    embedding=embedding,

    persist_directory=CHROMA_DIR

)

print("\nVector Database Created Successfully")