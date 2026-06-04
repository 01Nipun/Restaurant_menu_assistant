"""
Vector Store using ChromaDB + Vertex AI Embeddings.
NO HuggingFace dependency - everything runs through GCP.
"""

import json
import os
import chromadb
from chromadb.api.types import Documents, Embeddings, EmbeddingFunction
from langchain_google_vertexai import VertexAIEmbeddings
from config import (
    CHROMA_DB_PATH, CHROMA_COLLECTION, MENU_DATA_PATH,
    SIMILARITY_THRESHOLD, TOP_K, PROJECT_ID, LOCATION, EMBEDDING_MODEL
)


# ============================================================
# Custom Embedding Function for ChromaDB using Vertex AI
# ============================================================
class VertexAIChromaEmbedding(EmbeddingFunction[Documents]):
    """
    Wraps Vertex AI Embeddings so ChromaDB can use them directly.
    No HuggingFace, no local model download needed.
    """

    def __init__(self):
        self.model = VertexAIEmbeddings(
            model_name=EMBEDDING_MODEL,
            project=PROJECT_ID,
            location=LOCATION
        )
        print(f"Vertex AI Embedding model loaded: {EMBEDDING_MODEL}")

    def __call__(self, input: Documents) -> Embeddings:
        """Convert list of texts to list of embedding vectors."""
        all_embeddings = []
        batch_size = 100

        for i in range(0, len(input), batch_size):
            batch = input[i:i + batch_size]
            batch_embeddings = self.model.embed_documents(batch)
            all_embeddings.extend(batch_embeddings)

        return all_embeddings


# ============================================================
# Vector Store Class
# ============================================================
class MenuVectorStore:
    def __init__(self):
        self.embedding_fn = VertexAIChromaEmbedding()

        self.client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
            embedding_function=self.embedding_fn
        )

    def ingest_menu_data(self, json_path=MENU_DATA_PATH):
        """Load menu JSON, create embeddings via Vertex AI, store in ChromaDB."""
        if self.collection.count() > 0:
            print(f"ChromaDB already has {self.collection.count()} items. Skipping.")
            return self.collection.count()

        with open(json_path, "r") as f:
            menu_items = json.load(f)

        documents, metadatas, ids = [], [], []

        for item in menu_items:
            allergens_str = ", ".join(item["allergens"]) if item["allergens"] != ["none"] else "None"
            dietary_str = ", ".join(item["dietary_tags"])

            doc_text = (
                f"Dish: {item['dish_name']}. "
                f"Restaurant: {item['restaurant']}. "
                f"Cuisine: {item['cuisine']}. "
                f"Category: {item['category']}. "
                f"Description: {item['description']}. "
                f"Price: {item['price']} INR. "
                f"Dietary Tags: {dietary_str}. "
                f"Allergens: {allergens_str}. "
                f"Spice Level: {item['spice_level']}. "
                f"Rating: {item['rating']}/5 stars. "
                f"Calories: {item['calories']} kcal. "
                f"Preparation Time: {item.get('prep_time_minutes', item.get('prep_time_mins', 'N/A'))} minutes. "
                f"Available: {'Yes' if item.get('available', item.get('is_available', True)) else 'No'}. "
                f"Serves: {item.get('serves', 1)} person(s)."
            )

            documents.append(doc_text)
            metadatas.append({
                "dish_name": item["dish_name"],
                "restaurant": item["restaurant"],
                "cuisine": item["cuisine"],
                "category": item["category"],
                "price": float(item["price"]),
                "dietary_tags": json.dumps(item["dietary_tags"]),
                "allergens": json.dumps(item["allergens"]),
                "spice_level": item["spice_level"],
                "rating": float(item["rating"]),
                "is_available": item.get("available", item.get("is_available", True)),
                "calories": int(item["calories"]),
                "item_id": int(item["id"])
            })
            ids.append(f"menu_{item['id']}")

        batch_size = 100
        total = len(documents)

        for i in range(0, total, batch_size):
            end = min(i + batch_size, total)
            print(f"   Ingesting batch {i // batch_size + 1}/{(total + batch_size - 1) // batch_size} "
                  f"({end}/{total} items)...")

            self.collection.add(
                documents=documents[i:end],
                metadatas=metadatas[i:end],
                ids=ids[i:end]
            )

        print(f"Ingested {total} menu items into ChromaDB using Vertex AI embeddings!")
        return total

    def query(self, query_text, top_k=TOP_K, similarity_threshold=SIMILARITY_THRESHOLD):
        """Search ChromaDB. Returns chunks with similarity >= threshold."""
        results = self.collection.query(
            query_texts=[query_text],
            n_results=top_k,
            include=["documents", "metadatas", "distances"]
        )

        filtered = []
        for i, distance in enumerate(results["distances"][0]):
            similarity = 1 - distance
            if similarity >= similarity_threshold:
                filtered.append({
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "similarity": round(similarity, 4),
                    "source_id": results["ids"][0][i]
                })

        filtered.sort(key=lambda x: x["similarity"], reverse=True)
        return filtered

    def get_count(self):
        return self.collection.count()
