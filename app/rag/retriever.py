
import requests
import chromadb

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"

OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"


class ReinsuranceRetriever:

    def __init__(self):

        self.chroma_client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

        self.collection = self.chroma_client.get_collection(
            name="reinsurance_treaties"
        )

    def generate_query_embedding(self, question: str):

        response = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={
                "model": EMBEDDING_MODEL,
                "input": question
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["embeddings"][0]

    def search(self, question: str, top_k: int = 3):

        query_embedding = self.generate_query_embedding(question)

        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        retrieved_chunks = []

        if results["documents"]:

            for index, document in enumerate(results["documents"][0]):

                retrieved_chunks.append({
                    "content": document,
                    "metadata": results["metadatas"][0][index],
                    "distance": results["distances"][0][index]
                })

        return retrieved_chunks


if __name__ == "__main__":

    retriever = ReinsuranceRetriever()

    question = "What is the cession percentage under this treaty?"

    results = retriever.search(question, top_k=3)

    print("\n========== RETRIEVED TREATY KNOWLEDGE ==========\n")

    for index, result in enumerate(results, start=1):

        print(f"\n--- Result {index} ---")
        print("Source:", result["metadata"]["source"])
        print("Chunk:", result["metadata"]["chunk_number"])
        print("Distance:", result["distance"])
        print("Content:", result["content"])
