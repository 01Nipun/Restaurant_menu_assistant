"""
Supervisor Agent — Classifies user intent and routes to the correct workflow.
Updated with ORDER intent for food ordering.
"""

import json
from langchain_google_vertexai import ChatVertexAI
from config import PROJECT_ID, LOCATION, LLM_MODEL


class SupervisorAgent:
    def __init__(self):
        self.llm = ChatVertexAI(
            model_name=LLM_MODEL,
            project=PROJECT_ID,
            location=LOCATION,
            temperature=0,
            max_output_tokens=256
        )

    def classify_intent(self, query: str) -> dict:
        prompt = f"""You are a restaurant assistant query classifier. Classify the user query into EXACTLY ONE category.

Categories:
- order: User wants to ORDER/BUY food (e.g., "I want to order", "add to cart", "I'll have the", "get me", "place order for", "I'd like to order")
- dietary: About vegetarian, vegan, gluten-free, halal, keto, low-calorie, healthy options
- budget: About price, cost, affordable, cheap, expensive, under/over a specific amount
- allergen: About food allergies, allergens, nut-free, dairy-free, allergy safety
- recommendation: General food suggestions, best dishes, popular, top-rated, what to try
- order_history: User asks about past orders, previous orders, order status
- general: Menu info, ingredients, preparation, availability, anything else

User Query: "{query}"

Respond ONLY with valid JSON:
{{"intent": "<category>", "reasoning": "<one line explanation>"}}"""

        response = self.llm.invoke(prompt)

        try:
            content = response.content.strip()
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            result = json.loads(content)
        except (json.JSONDecodeError, IndexError):
            result = {"intent": "general", "reasoning": "Classification failed, defaulting to general"}

        valid_intents = {"dietary", "budget", "allergen", "recommendation", "general", "order", "order_history"}
        if result.get("intent") not in valid_intents:
            result["intent"] = "general"

        return result