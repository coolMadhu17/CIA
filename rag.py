from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings

embedding = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url="http://host.docker.internal:11434"
)

db = Chroma(
    persist_directory="chroma_db",
    embedding_function=embedding
)


def retrieve_context(part_number):

    docs = db.similarity_search(
        query=part_number,
        k=8
    )

    context = []
    metadata = []

    for doc in docs:

        meta = doc.metadata

        metadata.append(
            f"""
Document : {meta.get('document_name')}
Type : {meta.get('document_type')}
Component : {meta.get('component')}
Page : {meta.get('page')}
Sheet : {meta.get('sheet')}
Source : {meta.get('source')}
Confidence : {meta.get('confidence')}
"""
        )

        context.append(doc.page_content)

    return (
        "\n".join(metadata),
        "\n\n".join(context)
    )
