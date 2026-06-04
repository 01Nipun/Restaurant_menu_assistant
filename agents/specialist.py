"""
Specialist Agent — Generates grounded responses using ONLY retrieved context.
Uses GCP Vertex AI Gemini. Enhanced to list ALL items and suggest ordering.
"""

from langchain_google_vertexai import ChatVertexAI
from config import PROJECT_ID, LOCATION, LLM_MODEL


class SpecialistAgent:
    def __init__(self):
        self.llm = ChatVertexAI(
            model_name=LLM_MODEL,
            project=PROJECT_ID,
            location=LOCATION,
            temperature=0.2,
            max_output_tokens=4096
        )

    def generate_response(self, query: str, context: str, intent: str) -> str:
        prompt = f"""You are a Restaurant Menu Assistant. You MUST answer using ONLY the menu data provided below.

CRITICAL RULES:
1. You MUST list EVERY dish from the MENU CONTEXT that matches the user's query.
2. Do NOT show only 1 or 2 items when more items are available in the context. List ALL of them.
3. Present ALL matching dishes as a NUMBERED LIST with FULL details.
4. For EACH dish include: dish name, cuisine, price (with rupee symbol), rating, dietary tags, allergens.
5. Never invent dishes, prices, or allergens — use ONLY data from the context.
6. If information is not in the context, say: "I don't have that information in our menu data."
7. For ALLERGEN queries: list ALL allergens exactly as in source. This is a SAFETY matter.
8. For BUDGET queries: only show dishes within the requested price range.
9. For DIETARY queries: only show dishes matching the dietary requirement.
10. If a dish is unavailable, mention it clearly.
11. Include the source reference for each dish (e.g., [Source 1]).

IMPORTANT — AFTER listing the dishes, ALWAYS add this line at the end:
"\n\n**Would you like to order any of these dishes?** Just type: *'I want to order [dish name]'* to place your order!"

USER INTENT: {intent}

MENU CONTEXT:
{context}

USER QUESTION: {query}

Generate a comprehensive response listing ALL matching dishes:"""

        response = self.llm.invoke(prompt)
        return response.content
