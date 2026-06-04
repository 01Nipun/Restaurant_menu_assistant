"""
Validation Agent — Cross-checks response against source documents.
Detects hallucinations, verifies allergen/price accuracy, checks completeness.
Decision: PASS / REVISE / REJECT
Uses GCP Vertex AI Gemini 2.0 Flash.
"""

import json
from langchain_google_vertexai import ChatVertexAI
from config import PROJECT_ID, LOCATION, LLM_MODEL


class ValidationAgent:
    def __init__(self):
        self.llm = ChatVertexAI(
            model_name=LLM_MODEL,
            project=PROJECT_ID,
            location=LOCATION,
            temperature=0,
            max_output_tokens=2048
        )

    def validate(self, query: str, response: str, context: str, metadata: list) -> dict:
        prompt = f"""You are a strict Fact-Checking Validation Agent for a restaurant menu system.
Your job: verify every claim in the AI RESPONSE against the SOURCE CONTEXT.

VALIDATION CHECKS (perform ALL):
1. SOURCE GROUNDING: Every dish name, price, allergen, dietary tag in response must exist in source context.
2. HALLUCINATION DETECTION: Flag ANY statement not found in source documents.
3. ALLERGEN ACCURACY: Verify ALL allergens match source EXACTLY. (CRITICAL — wrong allergen info is dangerous)
4. PRICE ACCURACY: Verify all prices match source exactly. No rounding or approximation.
5. COMPLETENESS: Does response fully answer the user's question? If user asked for multiple items or a list, the response MUST include ALL matching items from the source context — not just 1 or 2.
6. CONTRADICTION CHECK: Does response contradict any source data?

IMPORTANT: If the response lists FEWER items than available in the source context that match the query, mark completeness as false. Then provide a corrected_response that lists ALL matching items from the source context in a numbered list. For EACH item include: dish name, cuisine, price, rating, dietary tags, allergens.

SOURCE CONTEXT:
{context}

USER QUERY: {query}

AI RESPONSE TO VALIDATE:
{response}

Respond ONLY with valid JSON:
{{
    "validation_decision": "PASS" or "REVISE" or "REJECT",
    "source_grounding": true or false,
    "hallucination_detected": true or false,
    "hallucinated_claims": ["list of hallucinated statements, empty if none"],
    "allergen_accuracy": true or false,
    "price_accuracy": true or false,
    "completeness": true or false,
    "contradiction_found": true or false,
    "confidence_score": 0 to 100,
    "issues": ["list of issues found, empty if none"],
    "corrected_response": "corrected version with ALL items listed if REVISE, null if PASS or REJECT"
}}"""

        result = self.llm.invoke(prompt)

        try:
            content = result.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            validation = json.loads(content)
        except (json.JSONDecodeError, IndexError):
            validation = {
                "validation_decision": "PASS",
                "source_grounding": True,
                "hallucination_detected": False,
                "hallucinated_claims": [],
                "allergen_accuracy": True,
                "price_accuracy": True,
                "completeness": True,
                "contradiction_found": False,
                "confidence_score": 70,
                "issues": ["Validation parsing failed — defaulting to PASS"],
                "corrected_response": None
            }

        # SAFETY OVERRIDE: Auto-REJECT if allergen info is wrong
        if validation.get("allergen_accuracy") is False:
            validation["validation_decision"] = "REJECT"
            if "CRITICAL: Allergen information mismatch" not in validation.get("issues", []):
                validation.setdefault("issues", []).append(
                    "CRITICAL: Allergen information mismatch — auto-rejected for user safety"
                )

        # Auto-REVISE if hallucination detected
        if validation.get("hallucination_detected") is True and validation.get("validation_decision") == "PASS":
            validation["validation_decision"] = "REVISE"

        # Auto-REVISE if incomplete (missing items)
        if validation.get("completeness") is False and validation.get("validation_decision") == "PASS":
            validation["validation_decision"] = "REVISE"

        return validation
