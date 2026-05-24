"""
Demo script for MiMo Recipe Generator.
"""

import asyncio
from src.core.engine import RecipeGenEngine
from src.utils.helpers import format_recipe_display, calculate_total_nutrition


async def main():
    print("=" * 60)
    print("🍳 MiMo Recipe Generator — Demo")
    print("=" * 60)

    engine = RecipeGenEngine(api_key="demo-key")

    print("\n🥘 Available: chicken, rice, garlic, onion, tomato")
    result = await engine.process({
        "ingredients": ["chicken", "rice", "garlic", "onion", "tomato"],
        "servings": 4,
        "dietary": []
    })

    for recipe in result.get("recipes", []):
        print("\n" + format_recipe_display(recipe))

    if result.get("avg_nutrition"):
        n = result["avg_nutrition"]
        print(f"\n📊 Average Nutrition: {n['calories']} cal | {n['protein_g']}g protein")

    print("\n✅ Demo complete!")


if __name__ == "__main__":
    asyncio.run(main())
