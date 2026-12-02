import chromadb

from src.embeddings import EmbeddingModel

DB_PATH = "chroma_db"
COLLECTION_NAME = "mindsource_documents"

class Retriever:
    def __init__(self, top_k=5):
        self.client = chromadb.PersistentClient(path=DB_PATH)

        self.collection = self.client.get_collection(
            name=COLLECTION_NAME
        )

        self.embedding_model = EmbeddingModel()
        self.top_k = top_k

    def retrieve(self, question):
        question_embedding = self.embedding_model.encode_query(
            question
        )

        results = self.collection.query(
            query_embeddings=[question_embedding],
            n_results=min(self.top_k, self.collection.count()),
            include=["documents", "metadatas", "distances"]
        )

        retrieved_chunks = []

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for index, (document, metadata, distance) in enumerate(
            zip(documents, metadatas, distances),
            start=1
        ):
            retrieved_chunks.append({
                "source_label": f"S{index}",
                "text": document,
                "metadata": metadata,
                "distance": distance
            })

        return retrieved_chunks