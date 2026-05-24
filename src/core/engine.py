"""
RecipeGenEngine — AI Recipe Generator powered by MiMo V2.5

Takes available ingredients and generates complete recipes
with step-by-step instructions, nutrition info, and difficulty ratings.
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict

import requests

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert chef and nutritionist AI. Given a set of available ingredients,
dietary restrictions, and preferences, generate complete recipes.

For each recipe, provide:
1. RECIPE NAME: Creative, appealing name
2. DESCRIPTION: Brief appetizing description
3. DIFFICULTY: easy, medium, or hard
4. PREP_TIME: minutes
5. COOK_TIME: minutes
6. SERVINGS: number
7. INGREDIENTS: list with exact measurements (for the given servings)
8. STEPS: numbered step-by-step instructions
9. NUTRITION: per serving - calories, protein_g, carbs_g, fat_g, fiber_g
10. TIPS: cooking tips or variations
11. TAGS: dietary tags (e.g., vegetarian, gluten-free, dairy-free)
12. PAIRING: suggested side dishes or drinks

Generate 2-3 recipes that best use the provided ingredients.
Prioritize recipes that use most of the given ingredients.
Always include pantry staples (salt, pepper, oil) as assumed available.

Respond in structured JSON:
{
  "recipes": [
    {
      "name": "...",
      "description": "...",
      "difficulty": "easy/medium/hard",
      "prep_time": N,
      "cook_time": N,
      "servings": N,
      "ingredients": [{"item": "...", "amount": "...", "unit": "..."}],
      "steps": ["Step 1...", "Step 2..."],
      "nutrition": {"calories": N, "protein_g": N, "carbs_g": N, "fat_g": N, "fiber_g": N},
      "tips": ["tip 1", "tip 2"],
      "tags": ["tag1", "tag2"],
      "pairing": ["side 1", "side 2"]
    }
  ],
  "shopping_list": ["item not in pantry but recommended"],
  "chef_notes": "General cooking advice for this meal"
}
"""

# Common dietary filters
DIETARY_FILTERS = [
    "vegetarian", "vegan", "gluten-free", "dairy-free", "keto",
    "low-carb", "high-protein", "nut-free", "halal", "kosher"
]

# Ingredient nutrition database (approximate per 100g)
INGREDIENT_NUTRITION = {
    "chicken breast": {"calories": 165, "protein": 31, "carbs": 0, "fat": 3.6, "fiber": 0},
    "rice": {"calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3, "fiber": 0.4},
    "broccoli": {"calories": 34, "protein": 2.8, "carbs": 7, "fat": 0.4, "fiber": 2.6},
    "salmon": {"calories": 208, "protein": 20, "carbs": 0, "fat": 13, "fiber": 0},
    "pasta": {"calories": 131, "protein": 5, "carbs": 25, "fat": 1.1, "fiber": 1.8},
    "eggs": {"calories": 155, "protein": 13, "carbs": 1.1, "fat": 11, "fiber": 0},
    "tofu": {"calories": 76, "protein": 8, "carbs": 1.9, "fat": 4.8, "fiber": 0.3},
    "sweet potato": {"calories": 86, "protein": 1.6, "carbs": 20, "fat": 0.1, "fiber": 3},
    "beef": {"calories": 250, "protein": 26, "carbs": 0, "fat": 15, "fiber": 0},
    "avocado": {"calories": 160, "protein": 2, "carbs": 9, "fat": 15, "fiber": 7},
}


@dataclass
class RecipeRequest:
    """Input data for recipe generation."""
    ingredients: List[str]
    dietary: List[str] = field(default_factory=list)
    servings: int = 2
    cuisine: str = ""
    difficulty: str = ""  # easy, medium, hard
    time_limit: int = 0  # max total minutes, 0 = no limit
    exclude: List[str] = field(default_factory=list)
    language: str = "en"


class RecipeGenEngine:
    """AI-powered recipe generation engine using MiMo V2.5."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.environ.get("MIMO_API_KEY", "")
        self.api_url = os.environ.get(
            "MIMO_API_URL",
            "https://api.xiaomi.com/v1/chat/completions"
        )
        self.model = os.environ.get("MIMO_MODEL", "MiMo-V2.5")

    def _build_user_prompt(self, data: RecipeRequest) -> str:
        """Build the user prompt from recipe request."""
        prompt = f"Available Ingredients: {', '.join(data.ingredients)}\n"
        prompt += f"Servings: {data.servings}\n"
        if data.dietary:
            prompt += f"Dietary Requirements: {', '.join(data.dietary)}\n"
        if data.cuisine:
            prompt += f"Preferred Cuisine: {data.cuisine}\n"
        if data.difficulty:
            prompt += f"Max Difficulty: {data.difficulty}\n"
        if data.time_limit:
            prompt += f"Time Limit: {data.time_limit} minutes total\n"
        if data.exclude:
            prompt += f"Exclude: {', '.join(data.exclude)}\n"
        prompt += "\nGenerate 2-3 complete recipes using these ingredients."
        return prompt

    def _parse_response(self, raw: str) -> Dict[str, Any]:
        """Parse the MiMo response."""
        try:
            json_start = raw.find('{')
            json_end = raw.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                return json.loads(raw[json_start:json_end])
        except (json.JSONDecodeError, AttributeError):
            pass
        return {
            "recipes": [{"name": "Parsed Recipe", "description": raw[:500],
                         "difficulty": "medium", "prep_time": 15, "cook_time": 30,
                         "servings": 2, "ingredients": [], "steps": [raw],
                         "nutrition": {"calories": 0}, "tips": [], "tags": [], "pairing": []}],
            "shopping_list": [],
            "chef_notes": "API response could not be fully parsed"
        }

    def _generate_fallback(self, data: RecipeRequest) -> str:
        """Generate fallback when API unavailable."""
        ingredients_str = ", ".join(data.ingredients)
        return json.dumps({
            "recipes": [{
                "name": f"Simple {data.ingredients[0].title() if data.ingredients else 'Mixed'} Bowl",
                "description": f"A quick bowl using {ingredients_str}",
                "difficulty": "easy",
                "prep_time": 10,
                "cook_time": 20,
                "servings": data.servings,
                "ingredients": [{"item": i, "amount": "1", "unit": "cup"} for i in data.ingredients[:6]],
                "steps": [
                    f"Prepare all {ingredients_str}",
                    "Cook or combine ingredients as desired",
                    "Season to taste and serve"
                ],
                "nutrition": {"calories": 350, "protein": 25, "carbs": 30, "fat": 12, "fiber": 5},
                "tips": ["Add your favorite spices", "Adjust cooking time to preference"],
                "tags": data.dietary or ["general"],
                "pairing": ["Green salad", "Crusty bread"]
            }],
            "shopping_list": [],
            "chef_notes": "Fallback recipe — MiMo API was unavailable"
        })

    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process recipe generation request through MiMo V2.5."""
        recipe_req = RecipeRequest(
            ingredients=input_data.get("ingredients", []),
            dietary=input_data.get("dietary", []),
            servings=input_data.get("servings", 2),
            cuisine=input_data.get("cuisine", ""),
            difficulty=input_data.get("difficulty", ""),
            time_limit=input_data.get("time_limit", 0),
            exclude=input_data.get("exclude", []),
            language=input_data.get("language", "en"),
        )

        if not recipe_req.ingredients:
            return {"error": "Please provide at least one ingredient"}

        user_prompt = self._build_user_prompt(recipe_req)

        try:
            response = requests.post(
                self.api_url,
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 2500,
                },
                timeout=30,
            )
            response.raise_for_status()
            raw_content = response.json()["choices"][0]["message"]["content"]
        except requests.RequestException as e:
            logger.error("MiMo API call failed: %s", e)
            raw_content = self._generate_fallback(recipe_req)

        result = self._parse_response(raw_content)
        result["input_ingredients"] = recipe_req.ingredients
        return result
