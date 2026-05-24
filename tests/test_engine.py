"""
Tests for the RecipeGenEngine.
"""

import pytest
import asyncio
from src.core.engine import RecipeGenEngine
from src.utils.helpers import (
    categorize_ingredient, parse_ingredient_list, format_recipe_display,
    calculate_total_nutrition, get_shopping_list
)


class TestRecipeGenEngine:
    def setup_method(self):
        self.engine = RecipeGenEngine(api_key="test-key")

    def test_build_prompt(self):
        from src.core.engine import RecipeRequest
        req = RecipeRequest(ingredients=["chicken", "rice"], dietary=["gluten-free"], servings=4)
        prompt = self.engine._build_user_prompt(req)
        assert "chicken" in prompt
        assert "gluten-free" in prompt
        assert "4" in prompt

    def test_parse_response(self):
        raw = '{"recipes": [{"name": "Test Recipe", "difficulty": "easy", "prep_time": 10, "cook_time": 20, "servings": 2, "ingredients": [], "steps": ["Step 1"], "nutrition": {"calories": 300}}], "shopping_list": [], "chef_notes": "test"}'
        result = self.engine._parse_response(raw)
        assert len(result["recipes"]) == 1
        assert result["recipes"][0]["name"] == "Test Recipe"

    def test_fallback_response(self):
        from src.core.engine import RecipeRequest
        req = RecipeRequest(ingredients=["chicken", "rice"])
        raw = self.engine._generate_fallback(req)
        assert "chicken" in raw
        assert "recipes" in raw


class TestHelpers:
    def test_categorize_ingredient(self):
        assert categorize_ingredient("chicken") == "protein"
        assert categorize_ingredient("rice") == "grain"
        assert categorize_ingredient("broccoli") == "vegetable"

    def test_parse_ingredient_list(self):
        result = parse_ingredient_list("chicken, rice and garlic")
        assert "chicken" in result
        assert "rice" in result
        assert "garlic" in result

    def test_format_recipe(self):
        recipe = {"name": "Test", "description": "A test", "difficulty": "easy", "prep_time": 10, "cook_time": 20, "servings": 2, "ingredients": ["chicken"], "steps": ["Cook it"], "nutrition": {"calories": 300}}
        text = format_recipe_display(recipe)
        assert "Test" in text
        assert "chicken" in text

    def test_total_nutrition(self):
        recipes = [
            {"nutrition": {"calories": 300, "protein_g": 20, "carbs_g": 30, "fat_g": 10, "fiber_g": 3}},
            {"nutrition": {"calories": 500, "protein_g": 30, "carbs_g": 50, "fat_g": 20, "fiber_g": 5}}
        ]
        avg = calculate_total_nutrition(recipes)
        assert avg["calories"] == 400

    def test_shopping_list(self):
        shopping = get_shopping_list(["chicken", "rice", "truffle oil"], ["chicken", "rice"])
        assert "truffle oil" in shopping
        assert "chicken" not in shopping
