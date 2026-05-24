"""
Utility functions for the Recipe Generator.
"""

import re
from typing import List, Dict, Optional


# Common ingredient categories
INGREDIENT_CATEGORIES = {
    "protein": ["chicken", "beef", "pork", "fish", "salmon", "tofu", "eggs", "beans", "lentils"],
    "grain": ["rice", "pasta", "bread", "quinoa", "oats", "flour", "noodles"],
    "vegetable": ["broccoli", "carrot", "onion", "garlic", "tomato", "potato", "spinach", "pepper"],
    "fruit": ["apple", "banana", "lemon", "orange", "avocado", "berry", "mango"],
    "dairy": ["milk", "cheese", "butter", "yogurt", "cream"],
    "spice": ["salt", "pepper", "cumin", "paprika", "oregano", "basil", "cinnamon", "ginger"],
    "oil": ["olive oil", "vegetable oil", "sesame oil", "coconut oil"],
}


def categorize_ingredient(ingredient: str) -> str:
    """Categorize an ingredient into its food group."""
    ing_lower = ingredient.lower().strip()
    for category, items in INGREDIENT_CATEGORIES.items():
        if any(item in ing_lower or ing_lower in item for item in items):
            return category
    return "other"


def parse_ingredient_list(text: str) -> List[str]:
    """Parse freeform ingredient text into a clean list."""
    parts = re.split(r'[,;\n]|\band\b', text)
    return [p.strip().strip('.') for p in parts if p.strip()]


def estimate_difficulty(ingredients: List[str], steps_count: int = 0) -> str:
    """Estimate recipe difficulty based on ingredients and complexity."""
    if len(ingredients) <= 4:
        return "easy"
    elif len(ingredients) <= 8:
        return "medium"
    return "hard"


def format_recipe_display(recipe: Dict) -> str:
    """Format a recipe dict into readable text."""
    lines = []
    lines.append(f"🍽️ {recipe.get('name', 'Untitled Recipe')}")
    lines.append(f"   {recipe.get('description', '')}")
    lines.append(f"   Difficulty: {recipe.get('difficulty', 'N/A')} | Prep: {recipe.get('prep_time', 0)}min | Cook: {recipe.get('cook_time', 0)}min")
    lines.append(f"   Servings: {recipe.get('servings', 2)}")
    lines.append("\n   Ingredients:")
    for ing in recipe.get("ingredients", []):
        if isinstance(ing, dict):
            lines.append(f"     • {ing.get('amount', '')} {ing.get('unit', '')} {ing.get('item', '')}")
        else:
            lines.append(f"     • {ing}")
    lines.append("\n   Steps:")
    for i, step in enumerate(recipe.get("steps", []), 1):
        lines.append(f"     {i}. {step}")
    nut = recipe.get("nutrition", {})
    if nut:
        lines.append(f"\n   Nutrition: {nut.get('calories', 0)} cal | {nut.get('protein_g', 0)}g protein | {nut.get('carbs_g', 0)}g carbs | {nut.get('fat_g', 0)}g fat")
    return "\n".join(lines)


def calculate_total_nutrition(recipes: List[Dict]) -> Dict[str, float]:
    """Calculate average nutrition across multiple recipes."""
    if not recipes:
        return {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0, "fiber_g": 0}
    totals = {"calories": 0, "protein_g": 0, "carbs_g": 0, "fat_g": 0, "fiber_g": 0}
    for r in recipes:
        nut = r.get("nutrition", {})
        for key in totals:
            totals[key] += nut.get(key, 0)
    count = len(recipes)
    return {k: round(v / count, 1) for k, v in totals.items()}


def get_shopping_list(ingredients: List[str], pantry: List[str] = None) -> List[str]:
    """Generate a shopping list of ingredients not in the pantry."""
    pantry = set(i.lower() for i in (pantry or []))
    return [i for i in ingredients if i.lower() not in pantry]
