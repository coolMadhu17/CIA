from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

embedding = OllamaEmbeddings(
    model="nomic-embed-text"
)

db = Chroma(
    persist_directory="chroma_db",
    embedding_function=embedding
)

def search_component(part_number):

    docs = db.similarity_search(
        part_number,
        k=3
    )

    context = ""

    for doc in docs:
        context += doc.page_content
        context += "\n\n----------------------\n\n"

    return context