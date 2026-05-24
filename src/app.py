"""
Flask web application for MiMo Recipe Generator.
"""

import asyncio
import os
from flask import Flask, render_template, request, jsonify
from src.core.engine import RecipeGenEngine
from src.utils.helpers import format_recipe_display, calculate_total_nutrition

app = Flask(__name__, template_folder="src/templates")
engine = RecipeGenEngine()


@app.route("/")
def index():
    """Render the recipe generator page."""
    return render_template("index.html")


@app.route("/api/generate", methods=["POST"])
def generate_recipes():
    """API endpoint for recipe generation."""
    data = request.get_json()
    if not data or "ingredients" not in data:
        return jsonify({"error": "Please provide at least one ingredient"}), 400

    ingredients = data["ingredients"]
    if isinstance(ingredients, str):
        ingredients = [i.strip() for i in ingredients.split(",") if i.strip()]

    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(engine.process({
            "ingredients": ingredients,
            "dietary": data.get("dietary", []),
            "servings": data.get("servings", 2),
            "cuisine": data.get("cuisine", ""),
            "difficulty": data.get("difficulty", ""),
            "time_limit": data.get("time_limit", 0),
            "exclude": data.get("exclude", []),
        }))
    finally:
        loop.close()

    # Add display formatting
    if "recipes" in result:
        result["formatted_recipes"] = [format_recipe_display(r) for r in result["recipes"]]
        result["avg_nutrition"] = calculate_total_nutrition(result["recipes"])

    return jsonify(result)


@app.route("/api/ingredients/common", methods=["GET"])
def common_ingredients():
    """Return a list of common ingredients grouped by category."""
    from src.utils.helpers import INGREDIENT_CATEGORIES
    return jsonify(INGREDIENT_CATEGORIES)


@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({"status": "healthy", "service": "mimo-recipe-gen"})


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
