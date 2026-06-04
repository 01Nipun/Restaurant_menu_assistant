"""
Accuracy Checker Agent — Scores response accuracy, calculates metrics, logs to SQLite.
Faithfulness (0-100%), Relevance (0-100%), Source Coverage, Confidence Level.
Asks user for 1-5 star feedback. Logs everything.
Uses GCP Vertex AI Gemini 1.5 Flash.
"""

import json
from langchain_google_vertexai import ChatVertexAI
from db.sqlite_logger import AccuracyLogger
from config import (
    PROJECT_ID, LOCATION, LLM_MODEL,
    WEIGHT_FAITHFULNESS, WEIGHT_RELEVANCE, WEIGHT_COVERAGE, WEIGHT_VALIDATION,
    HIGH_CONFIDENCE_THRESHOLD, MEDIUM_CONFIDENCE_THRESHOLD
)

class AccuracyCheckerAgent:
    def __init__(self):
        self.llm = ChatVertexAI(
            model_name=LLM_MODEL,
            project=PROJECT_ID,
            location=LOCATION,
            temperature=0,
            max_output_tokens=512
        )
        self.logger = AccuracyLogger()

    def _parse_score(self, llm_response, key, default=75):
        """Safely parse a numeric score from LLM JSON response."""
        try:
            content = llm_response.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            data = json.loads(content)
            score = float(data.get(key, default))
            return max(0, min(100, score))  # Clamp 0-100
        except (json.JSONDecodeError, ValueError, IndexError):
            return default

    def check_accuracy(self, query: str, response: str, context: str,
                       retrieved_chunks: list, validation_result: dict) -> dict:

        # ---- 1. Faithfulness Score ----
        faith_prompt = f"""Score the FAITHFULNESS of this response (0-100).
Faithfulness = percentage of claims in the response that are directly supported by the source context.
100 = every claim is in the source. 0 = nothing matches.

SOURCE CONTEXT:
{context}

AI RESPONSE:
{response}

Respond ONLY with JSON: {{"faithfulness_score": <number>}}"""

        faith_response = self.llm.invoke(faith_prompt)
        faithfulness_score = self._parse_score(faith_response, "faithfulness_score", 75)

        # ---- 2. Relevance Score ----
        rel_prompt = f"""Score the RELEVANCE of this response (0-100).
Relevance = how well does the response actually answer the user's question.
100 = perfectly answers. 0 = completely irrelevant.

USER QUESTION: {query}

AI RESPONSE: {response}

Respond ONLY with JSON: {{"relevance_score": <number>}}"""

        rel_response = self.llm.invoke(rel_prompt)
        relevance_score = self._parse_score(rel_response, "relevance_score", 75)

        # ---- 3. Source Coverage ----
        total_chunks = max(len(retrieved_chunks), 1)
        chunks_used = 0
        for chunk in retrieved_chunks:
            dish = chunk.get("metadata", {}).get("dish_name", "")
            if dish and dish.lower() in response.lower():
                chunks_used += 1
        source_coverage = round((chunks_used / total_chunks) * 100, 1)

        # ---- 4. Validation Confidence ----
        validation_confidence = validation_result.get("confidence_score", 70)

        # ---- 5. Overall Accuracy (Weighted) ----
        overall_accuracy = round(
            (WEIGHT_FAITHFULNESS * faithfulness_score) +
            (WEIGHT_RELEVANCE * relevance_score) +
            (WEIGHT_COVERAGE * source_coverage) +
            (WEIGHT_VALIDATION * validation_confidence),
            1
        )

        # ---- 6. Confidence Level ----
        if overall_accuracy >= HIGH_CONFIDENCE_THRESHOLD:
            confidence_level = "HIGH"
        elif overall_accuracy >= MEDIUM_CONFIDENCE_THRESHOLD:
            confidence_level = "MEDIUM"
        else:
            confidence_level = "LOW"

        # ---- 7. Sources Used List ----
        sources_used = []
        for chunk in retrieved_chunks:
            meta = chunk.get("metadata", {})
            sources_used.append({
                "source_id": chunk.get("source_id", "unknown"),
                "dish": meta.get("dish_name", "Unknown"),
                "restaurant": meta.get("restaurant", "Unknown"),
                "similarity": chunk.get("similarity", 0)
            })

        # ---- 8. Log to SQLite ----
        log_id = self.logger.log_response(
            query=query,
            response=response,
            faithfulness_score=faithfulness_score,
            relevance_score=relevance_score,
            confidence_level=confidence_level,
            sources_used=sources_used,
            validation_result=validation_result.get("validation_decision", "PASS"),
            source_coverage=source_coverage,
            overall_accuracy=overall_accuracy
        )

        return {
            "log_id": log_id,
            "faithfulness_score": faithfulness_score,
            "relevance_score": relevance_score,
            "source_coverage": source_coverage,
            "validation_confidence": validation_confidence,
            "overall_accuracy": overall_accuracy,
            "confidence_level": confidence_level,
            "sources_used": sources_used,
            "disclaimer": "⚠️ Lower confidence — please verify this information independently." if confidence_level == "LOW" else None
        }

    def record_user_feedback(self, log_id: int, rating: int):
        """Store user's 1-5 star rating for a response."""
        self.logger.update_user_rating(log_id, max(1, min(5, rating)))

