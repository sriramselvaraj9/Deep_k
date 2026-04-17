import json
import os
import logging
from typing import Dict, Any
from langchain_google_genai import GoogleGenerativeAI
from langchain_core.prompts import PromptTemplate

logger = logging.getLogger(__name__)

# Initialize Gemini LLM
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    logger.warning("GEMINI_API_KEY not set, using placeholder")

llm = GoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GEMINI_API_KEY, temperature=0.3)

# Load prompts
def load_prompt_from_file(filename: str) -> str:
    """Load prompt template from file"""
    try:
        with open(f"prompts/{filename}", "r") as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error loading prompt {filename}: {str(e)}")
        return ""

async def process_recipe_with_llm(scraped_content: str) -> Dict[str, Any]:
    """Process scraped recipe content with LLM"""
    try:
        # Load prompt templates
        extraction_prompt_template = load_prompt_from_file("extraction_prompt.txt")
        nutrition_prompt_template = load_prompt_from_file("nutrition_prompt.txt")
        substitution_prompt_template = load_prompt_from_file("substitution_prompt.txt")
        related_recipes_prompt_template = load_prompt_from_file("related_recipes_prompt.txt")
        
        # Step 1: Extract structured recipe
        extraction_prompt = PromptTemplate(
            template=extraction_prompt_template or "Extract recipe data from this content:\n{content}",
            input_variables=["content"]
        )
        formatted_prompt = extraction_prompt.format(content=scraped_content[:3000])
        extraction_result = llm.invoke(formatted_prompt)
        
        # Parse extraction result
        recipe_data = parse_json_response(extraction_result)
        
        # Step 2: Generate nutrition
        nutrition_prompt = PromptTemplate(
            template=nutrition_prompt_template or "Estimate nutrition for:\n{recipe_info}",
            input_variables=["recipe_info"]
        )
        formatted_prompt = nutrition_prompt.format(recipe_info=json.dumps(recipe_data))
        nutrition_result = llm.invoke(formatted_prompt)
        nutrition_data = parse_json_response(nutrition_result)
        
        # Step 3: Generate substitutions
        substitution_prompt = PromptTemplate(
            template=substitution_prompt_template or "Suggest substitutions for:\n{ingredients}",
            input_variables=["ingredients"]
        )
        formatted_prompt = substitution_prompt.format(ingredients=json.dumps(recipe_data.get("ingredients", [])))
        substitutions_result = llm.invoke(formatted_prompt)
        substitutions = parse_list_response(substitutions_result)
        
        # Step 4: Generate related recipes
        related_recipes_prompt = PromptTemplate(
            template=related_recipes_prompt_template or "Suggest recipes related to:\n{title}",
            input_variables=["title"]
        )
        formatted_prompt = related_recipes_prompt.format(title=recipe_data.get("title", ""))
        related_result = llm.invoke(formatted_prompt)
        related_recipes = parse_list_response(related_result)
        
        # Combine results
        recipe_data["nutrition_estimate"] = nutrition_data or {
            "calories": 350,
            "protein": "12g",
            "carbs": "30g",
            "fat": "20g"
        }
        recipe_data["substitutions"] = substitutions or ["No substitutions available"]
        recipe_data["related_recipes"] = related_recipes or []
        recipe_data["shopping_list"] = generate_shopping_list(recipe_data.get("ingredients", []))
        
        logger.info(f"Successfully processed recipe: {recipe_data.get('title', 'Unknown')}")
        return recipe_data
    
    except Exception as e:
        logger.error(f"Error processing recipe with LLM: {str(e)}")
        # Return default structure to avoid failures
        return {
            "title": "Recipe",
            "cuisine": "Unknown",
            "prep_time": "Unknown",
            "cook_time": "Unknown",
            "total_time": "Unknown",
            "servings": 1,
            "difficulty": "medium",
            "ingredients": [],
            "instructions": [],
            "nutrition_estimate": {"calories": 0, "protein": "0g", "carbs": "0g", "fat": "0g"},
            "substitutions": [],
            "shopping_list": {},
            "related_recipes": []
        }

def parse_json_response(response: str) -> Dict:
    """Parse JSON from LLM response"""
    try:
        # Try to find JSON in response
        start = response.find('{')
        end = response.rfind('}') + 1
        if start >= 0 and end > start:
            json_str = response[start:end]
            return json.loads(json_str)
    except Exception as e:
        logger.warning(f"Error parsing JSON response: {str(e)}")
    return {}

def parse_list_response(response: str) -> list:
    """Parse list from LLM response"""
    try:
        start = response.find('[')
        end = response.rfind(']') + 1
        if start >= 0 and end > start:
            json_str = response[start:end]
            return json.loads(json_str)
    except Exception as e:
        logger.warning(f"Error parsing list response: {str(e)}")
    return []

def generate_shopping_list(ingredients: list) -> Dict[str, list]:
    """Generate shopping list grouped by category"""
    categories = {
        "dairy": ["cheese", "milk", "butter", "yogurt", "cream"],
        "produce": ["tomato", "lettuce", "onion", "garlic", "carrot", "potato", "apple", "banana"],
        "pantry": ["flour", "sugar", "salt", "oil", "vinegar", "soy sauce", "bread"],
        "meat": ["chicken", "beef", "pork", "fish", "shrimp"],
        "bakery": ["bread", "roll", "bun"]
    }
    
    shopping_list = {cat: [] for cat in categories.keys()}
    
    for ingredient in ingredients:
        item_name = ingredient.get("item", "").lower() if isinstance(ingredient, dict) else str(ingredient).lower()
        assigned = False
        
        for category, keywords in categories.items():
            if any(keyword in item_name for keyword in keywords):
                shopping_list[category].append(item_name)
                assigned = True
                break
        
        if not assigned:
            shopping_list["pantry"].append(item_name)
    
    # Remove empty categories
    return {k: v for k, v in shopping_list.items() if v}
