
import requests
import chromadb

from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[2]

TREATY_DIR = PROJECT_ROOT / "data" / "treaties"
CHROMA_DIR = PROJECT_ROOT / "data" / "chroma_db"

# Ollama configuration
OLLAMA_URL = "http://localhost:11434"
EMBEDDING_MODEL = "nomic-embed-text:latest"


class ReinsuranceDocumentLoader:

    def __init__(self):

        self.chroma_client = chromadb.PersistentClient(
            path=str(CHROMA_DIR)
        )

        self.collection = self.chroma_client.get_or_create_collection(
            name="reinsurance_treaties",
            metadata={"hnsw:space": "cosine"}
        )

    def load_document(self, file_path: Path):

        print(f"\nReading document: {file_path.name}")

        text = file_path.read_text(encoding="utf-8")

        return text


    def chunk_text(self, text: str, chunk_size=1000):

        # Split document into paragraphs
        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        chunks = []
        current_chunk = ""

        for paragraph in paragraphs:

            # Keep paragraphs together whenever possible
            if len(current_chunk) + len(paragraph) + 2 <= chunk_size:

                current_chunk += ("\n\n" if current_chunk else "") + paragraph

            else:

                if current_chunk:
                    chunks.append(current_chunk)

                current_chunk = paragraph

        if current_chunk:
            chunks.append(current_chunk)

        return chunks


    def generate_embeddings(self, chunks):

        print("Generating embeddings using Ollama...")

        response = requests.post(
            f"{OLLAMA_URL}/api/embed",
            json={
                "model": EMBEDDING_MODEL,
                "input": chunks
            },
            timeout=120
        )

        response.raise_for_status()

        return response.json()["embeddings"]

    def store_chunks(self, chunks, embeddings, file_name):
        self.collection.delete(
            where={"source": file_name}
        )

        ids = [
            f"{file_name}_chunk_{i}"
            for i in range(len(chunks))
        ]

        metadatas = [
            {
                "source": file_name,
                "chunk_number": i,
                "document_type": "treaty"
            }
            for i in range(len(chunks))
        ]

        self.collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Stored {len(chunks)} chunks in ChromaDB.")

    def process_document(self, file_path: Path):

        text = self.load_document(file_path)

        chunks = self.chunk_text(text)

        print(f"Total chunks created: {len(chunks)}")

        embeddings = self.generate_embeddings(chunks)

        self.store_chunks(
            chunks,
            embeddings,
            file_path.name
        )

        print("Document processing completed!")


if __name__ == "__main__":

    loader = ReinsuranceDocumentLoader()

    treaty_file = TREATY_DIR / "sample_property_treaty.txt"

    loader.process_document(treaty_file)
