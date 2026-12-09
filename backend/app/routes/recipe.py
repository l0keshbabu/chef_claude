from fastapi import APIRouter

from app.schemas.recipe import RecipeResponse,RecipeRequest
from app.services.recipe_service import generate_recipe

router = APIRouter(
    prefix="/api",
    tags=["Recipes"]

)

@router.post("/recipe",response_model=RecipeResponse)
def recipe(request:RecipeRequest):
    return generate_recipe(
        request.ingredients,
        request.cuisine
    )