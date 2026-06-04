"""
Order Agent — Processes food orders from user queries.
Extracts dish names, matches with menu data, places orders.
"""

import json
import re
from langchain_google_vertexai import ChatVertexAI
from config import PROJECT_ID, LOCATION, LLM_MODEL


class OrderAgent:
    def __init__(self):
        self.llm = ChatVertexAI(
            model_name=LLM_MODEL,
            project=PROJECT_ID,
            location=LOCATION,
            temperature=0,
            max_output_tokens=1024
        )

    def extract_order_items(self, query: str, menu_context: str) -> dict:
        """Extract ordered items from user query and match with menu data."""
        prompt = f"""You are a restaurant order processing system.

TASK: The user wants to place an order. Extract dish names from their message and match them with the MENU DATA below.

USER MESSAGE: "{query}"

AVAILABLE MENU ITEMS:
{menu_context}

INSTRUCTIONS:
1. Find dishes in the MENU DATA that match what the user wants to order
2. Use EXACT dish names, prices, and details from the MENU DATA
3. If a dish appears from multiple restaurants, pick the first one
4. If the user says "order this" or "order that", look at the conversation context for the dish name
5. Default quantity is 1 unless user says otherwise
6. If Available is "No", mark order_valid as false

You MUST respond with ONLY a JSON object, no other text, no markdown:
{{"items": [{{"dish_name": "exact name from menu", "restaurant": "restaurant from menu", "quantity": 1, "price": 280.0, "dietary_tags": ["vegetarian"], "allergens": ["dairy"]}}], "special_instructions": "", "order_valid": true, "message": "Found your items!"}}

If you cannot find the dish in menu data:
{{"items": [], "special_instructions": "", "order_valid": false, "message": "Sorry, I could not find that dish in our menu. Please check the dish name and try again."}}

RESPOND WITH ONLY JSON:"""

        response = self.llm.invoke(prompt)

        try:
            content = response.content.strip()

            # Remove markdown code blocks if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            # Try to find JSON object in the response
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                content = json_match.group()

            result = json.loads(content)

            # Validate structure
            if "items" not in result:
                result["items"] = []
            if "order_valid" not in result:
                result["order_valid"] = len(result["items"]) > 0
            if "message" not in result:
                result["message"] = "Order processed" if result["order_valid"] else "Could not process order"
            if "special_instructions" not in result:
                result["special_instructions"] = ""

            # Ensure prices are floats
            for item in result["items"]:
                item["price"] = float(item.get("price", 0))
                item["quantity"] = int(item.get("quantity", 1))
                if "dietary_tags" not in item:
                    item["dietary_tags"] = []
                if "allergens" not in item:
                    item["allergens"] = []
                if "restaurant" not in item:
                    item["restaurant"] = "N/A"

            # If items found but order_valid is false, fix it
            if result["items"] and not result["order_valid"]:
                result["order_valid"] = True

        except (json.JSONDecodeError, IndexError, AttributeError) as e:
            # Fallback: try to extract dish info manually from context
            result = self._fallback_extraction(query, menu_context)

        return result

    def _fallback_extraction(self, query: str, menu_context: str) -> dict:
        """Fallback: manually search for dish names in context."""
        query_lower = query.lower()
        found_items = []

        # Parse menu context lines to find dish matches
        lines = menu_context.split("Dish: ")
        for line in lines:
            if not line.strip():
                continue
            try:
                # Extract dish name
                dish_name = line.split(".")[0].strip()
                if not dish_name:
                    continue

                # Check if query mentions this dish (fuzzy match)
                dish_lower = dish_name.lower()
                query_words = [w for w in query_lower.split() if len(w) > 2]

                # Match if most important words are found
                match_count = sum(1 for w in query_words if w in dish_lower)
                if match_count >= 1 and any(w in dish_lower for w in query_words):
                    # Extract details
                    restaurant = "N/A"
                    price = 0
                    dietary = []
                    allergens = []

                    if "Restaurant: " in line:
                        restaurant = line.split("Restaurant: ")[1].split(".")[0].strip()
                    if "Price: " in line:
                        price_str = line.split("Price: ")[1].split(".")[0].strip()
                        price_str = re.sub(r'[^\d.]', '', price_str.replace("₹", "").replace("INR", ""))
                        try:
                            price = float(price_str)
                        except ValueError:
                            price = 0
                    if "Dietary Tags: " in line:
                        dietary_str = line.split("Dietary Tags: ")[1].split(".")[0].strip()
                        dietary = [t.strip() for t in dietary_str.split(",")]
                    if "Allergens: " in line:
                        allergens_str = line.split("Allergens: ")[1].split(".")[0].strip()
                        allergens = [a.strip() for a in allergens_str.split(",")]

                    found_items.append({
                        "dish_name": dish_name,
                        "restaurant": restaurant,
                        "quantity": 1,
                        "price": price,
                        "dietary_tags": dietary,
                        "allergens": allergens
                    })

                    if len(found_items) >= 3:
                        break
            except Exception:
                continue

        if found_items:
            return {
                "items": found_items[:1],  # Take best match
                "special_instructions": "",
                "order_valid": True,
                "message": f"Found {found_items[0]['dish_name']}!"
            }

        return {
            "items": [],
            "special_instructions": "",
            "order_valid": False,
            "message": "I could not find that dish in our menu. Please try with the exact dish name from our menu."
        }