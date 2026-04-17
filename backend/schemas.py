from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

class IngredientItem(BaseModel):
    quantity: str
    unit: str
    item: str

class NutritionEstimate(BaseModel):
    calories: int
    protein: str
    carbs: str
    fat: str

class RecipeCreate(BaseModel):
    url: str

class RecipeHistoryItem(BaseModel):
    id: int
    title: str
    cuisine: str
    difficulty: str
    created_at: Optional[str]

class RecipeResponse(BaseModel):
    id: int
    url: str
    title: str
    cuisine: str
    prep_time: str
    cook_time: str
    total_time: str
    servings: int
    difficulty: str
    ingredients: List[Dict]
    instructions: List[str]
    nutrition_estimate: Dict
    substitutions: List[str]
    shopping_list: Dict
    related_recipes: List[str]

    class Config:
        from_attributes = True
