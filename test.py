from langchain_ollama import OllamaEmbeddings

embeddings = OllamaEmbeddings(model="nomic-embed-text")

vector = embeddings.embed_query("STM32 Microcontroller")

print(len(vector))
print(vector[:10])
