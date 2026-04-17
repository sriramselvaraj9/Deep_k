from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import logging

from database import Base, engine, SessionLocal, Recipe
from scraper import scrape_recipe_url
from llm_processor import process_recipe_with_llm
from schemas import RecipeCreate, RecipeResponse, RecipeHistoryItem

load_dotenv()

# Initialize database
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Recipe Extractor API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class ExtractRecipeRequest(BaseModel):
    url: str

class ExtractRecipeResponse(BaseModel):
    id: int
    url: str
    title: str
    cuisine: str
    prep_time: str
    cook_time: str
    total_time: str
    servings: int
    difficulty: str
    ingredients: list
    instructions: list
    nutrition_estimate: dict
    substitutions: list
    shopping_list: dict
    related_recipes: list

@app.post("/api/extract-recipe", response_model=ExtractRecipeResponse)
async def extract_recipe(request: ExtractRecipeRequest, db: Session = Depends(get_db)):
    """Extract recipe from URL and process with LLM"""
    try:
        logger.info(f"Processing recipe URL: {request.url}")
        
        # Check if recipe already exists
        existing = db.query(Recipe).filter(Recipe.url == request.url).first()
        if existing:
            return ExtractRecipeResponse(**existing.to_dict())
        
        # Scrape the recipe
        try:
            scraped_content = scrape_recipe_url(request.url)
        except HTTPException as he:
            logger.error(f"Scraping error: {he.detail}")
            raise he
        
        if not scraped_content:
            raise HTTPException(status_code=400, detail="Failed to scrape recipe URL")
        
        # Process with LLM
        recipe_data = await process_recipe_with_llm(scraped_content)
        
        # Store in database
        db_recipe = Recipe(
            url=request.url,
            title=recipe_data["title"],
            cuisine=recipe_data["cuisine"],
            prep_time=recipe_data["prep_time"],
            cook_time=recipe_data["cook_time"],
            total_time=recipe_data["total_time"],
            servings=recipe_data["servings"],
            difficulty=recipe_data["difficulty"],
            ingredients=recipe_data["ingredients"],
            instructions=recipe_data["instructions"],
            nutrition_estimate=recipe_data["nutrition_estimate"],
            substitutions=recipe_data["substitutions"],
            shopping_list=recipe_data["shopping_list"],
            related_recipes=recipe_data["related_recipes"],
            raw_content=scraped_content
        )
        db.add(db_recipe)
        db.commit()
        db.refresh(db_recipe)
        
        logger.info(f"Recipe saved with ID: {db_recipe.id}")
        
        return ExtractRecipeResponse(**db_recipe.to_dict())
    
    except HTTPException as he:
        logger.error(f"HTTP Error {he.status_code}: {he.detail}")
        raise he
    except Exception as e:
        logger.error(f"Error processing recipe: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing recipe: {str(e)}")

@app.get("/api/recipes", response_model=list[RecipeHistoryItem])
async def get_recipes(db: Session = Depends(get_db)):
    """Get all saved recipes"""
    recipes = db.query(Recipe).order_by(Recipe.created_at.desc()).all()
    return [RecipeHistoryItem(**recipe.to_dict()) for recipe in recipes]

@app.get("/api/recipes/{recipe_id}", response_model=ExtractRecipeResponse)
async def get_recipe(recipe_id: int, db: Session = Depends(get_db)):
    """Get a specific recipe by ID"""
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return ExtractRecipeResponse(**recipe.to_dict())

@app.delete("/api/recipes/{recipe_id}")
async def delete_recipe(recipe_id: int, db: Session = Depends(get_db)):
    """Delete a recipe"""
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    db.delete(recipe)
    db.commit()
    return {"message": "Recipe deleted"}

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {"status": "ok"}

@app.post("/api/extract-recipe/demo", response_model=ExtractRecipeResponse)
async def extract_recipe_demo(db: Session = Depends(get_db)):
    """Demo endpoint - returns sample recipe data"""
    try:
        logger.info("Processing DEMO recipe request")
        
        # Use sample data for demo
        recipe_data = {
            "url": "https://demo.recipe.com/grilled-cheese",
            "title": "Classic Grilled Cheese Sandwich (DEMO)",
            "cuisine": "American",
            "prep_time": "5 mins",
            "cook_time": "10 mins",
            "total_time": "15 mins",
            "servings": 2,
            "difficulty": "easy",
            "ingredients": [
                {"quantity": "4", "unit": "slices", "item": "white bread"},
                {"quantity": "2", "unit": "slices", "item": "cheddar cheese"},
                {"quantity": "2", "unit": "tbsp", "item": "butter"}
            ],
            "instructions": [
                "Butter one side of each bread slice.",
                "Place cheese between two slices, butter side facing out.",
                "Heat a skillet over medium heat.",
                "Cook sandwich 3–4 minutes per side until golden brown.",
                "Slice and serve hot."
            ],
            "nutrition_estimate": {
                "calories": 350,
                "protein": "12g",
                "carbs": "30g",
                "fat": "20g"
            },
            "substitutions": [
                "Use olive oil instead of butter",
                "Try whole wheat bread for more fiber",
                "Swap with mozzarella for a milder cheese"
            ],
            "shopping_list": {
                "dairy": ["cheddar cheese", "butter"],
                "bakery": ["white bread"]
            },
            "related_recipes": [
                "Tomato Soup",
                "French Onion Grilled Cheese",
                "Caprese Sandwich"
            ]
        }
        
        # Store in database
        db_recipe = Recipe(
            url=recipe_data["url"],
            title=recipe_data["title"],
            cuisine=recipe_data["cuisine"],
            prep_time=recipe_data["prep_time"],
            cook_time=recipe_data["cook_time"],
            total_time=recipe_data["total_time"],
            servings=recipe_data["servings"],
            difficulty=recipe_data["difficulty"],
            ingredients=recipe_data["ingredients"],
            instructions=recipe_data["instructions"],
            nutrition_estimate=recipe_data["nutrition_estimate"],
            substitutions=recipe_data["substitutions"],
            shopping_list=recipe_data["shopping_list"],
            related_recipes=recipe_data["related_recipes"],
            raw_content="[DEMO DATA]"
        )
        db.add(db_recipe)
        db.commit()
        db.refresh(db_recipe)
        
        logger.info(f"Demo recipe saved with ID: {db_recipe.id}")
        return ExtractRecipeResponse(**db_recipe.to_dict())
    
    except Exception as e:
        logger.error(f"Error processing demo recipe: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing recipe: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
