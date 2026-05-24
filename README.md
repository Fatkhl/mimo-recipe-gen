# 🍳 MiMo Recipe Generator

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![MiMo](https://img.shields.io/badge/AI-MiMo%20V2.5-orange)
![Flask](https://img.shields.io/badge/Web-Flask%203.0-red)

> 🥘 AI-powered Recipe Generator — input available ingredients, get complete recipes with steps, nutrition info, and difficulty rating.

## 🏗️ Architecture

```
┌─────────────────────────────────────────────┐
│           Recipe Web UI (HTML/JS)           │
├─────────────────────────────────────────────┤
│              Flask API Server               │
├──────────┬──────────┬───────────────────────┤
│Ingredient│ Nutrition│   Meal Planning       │
│ Analyzer │ Calculator│  Engine              │
├──────────┴──────────┴───────────────────────┤
│        RecipeGenEngine (MiMo V2.5)          │
├─────────────────────────────────────────────┤
│         Recipe DB & Ingredient DB           │
└─────────────────────────────────────────────┘
```

## 🚀 Quick Start

```bash
git clone https://github.com/Fatkhl/mimo-recipe-gen.git
cd mimo-recipe-gen
pip install -r requirements.txt
export MIMO_API_KEY="your-api-key"
python -m src.app
```

## 📖 Usage

### Python API
```python
from src.core.engine import RecipeGenEngine

engine = RecipeGenEngine()
result = await engine.process({
    "ingredients": ["chicken", "rice", "garlic", "onion"],
    "dietary": ["gluten-free"],
    "servings": 4
})
```

### curl
```bash
curl -X POST http://localhost:5000/api/generate \
  -H "Content-Type: application/json" \
  -d '{"ingredients": ["chicken", "rice", "garlic"], "servings": 4}'
```

## ⚙️ Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `MIMO_API_KEY` | MiMo API Key | — |
| `PORT` | Server port | 5000 |
| `MIMO_MODEL` | Model name | MiMo-V2.5 |

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
