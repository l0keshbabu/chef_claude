from pydantic import BaseModel

class RecipeRequest(BaseModel):
    ingredients:list[str]
    cuisine:str = ""

class RecipeResponse(BaseModel):
    recipe: str    