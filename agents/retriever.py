"""
Retriever Agent — Queries ChromaDB vector store and returns top-K relevant chunks.
Uses local all-MiniLM-L6-v2 embeddings (FREE, no API call).
Enhanced: Higher TOP_K and lower threshold for better coverage.
"""

import json
from utils.embeddings import MenuVectorStore
from config import TOP_K, SIMILARITY_THRESHOLD


class RetrieverAgent:
    def __init__(self, vector_store: MenuVectorStore = None):
        self.vector_store = vector_store or MenuVectorStore()

    def retrieve(self, query: str, top_k: int = TOP_K,
                 threshold: float = SIMILARITY_THRESHOLD) -> dict:
        """
        Query ChromaDB and return structured results.
        Returns dict with: status, chunks, context (assembled text), metadata
        """
        # Ensure we always retrieve enough items
        effective_top_k = max(top_k, 15)
        effective_threshold = max(0, threshold - 0.1)

        results = self.vector_store.query(
            query_text=query,
            top_k=effective_top_k,
            similarity_threshold=effective_threshold
        )

        if not results:
            return {
                "status": "no_results",
                "chunks": [],
                "context": "No relevant menu items found matching your query. Try rephrasing or broadening your search.",
                "metadata": [],
                "num_retrieved": 0
            }

        # Assemble structured context for downstream agents
        context_parts = []
        metadata_list = []

        for i, result in enumerate(results, 1):
            meta = result["metadata"]
            allergens = json.loads(meta.get("allergens", "[]")) if isinstance(meta.get("allergens"), str) else meta.get("allergens", [])
            dietary = json.loads(meta.get("dietary_tags", "[]")) if isinstance(meta.get("dietary_tags"), str) else meta.get("dietary_tags", [])

            context_parts.append(
                f"[Source {i} | ID: {result['source_id']} | Similarity: {result['similarity']}]\n"
                f"{result['document']}"
            )

            metadata_list.append({
                "source_id": result["source_id"],
                "dish_name": meta.get("dish_name", "Unknown"),
                "restaurant": meta.get("restaurant", "Unknown"),
                "cuisine": meta.get("cuisine", "Unknown"),
                "price": meta.get("price", 0),
                "allergens": allergens,
                "dietary_tags": dietary,
                "rating": meta.get("rating", 0),
                "similarity": result["similarity"],
                "is_available": meta.get("is_available", True)
            })

        return {
            "status": "success",
            "chunks": results,
            "context": "\n\n".join(context_parts),
            "metadata": metadata_list,
            "num_retrieved": len(results)
        }
