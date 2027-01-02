from pydantic import BaseModel,ConfigDict,Field

class RecipeRequest(BaseModel):
    ingredients:list[str]
    cuisine:str = ""

class RecipeResponse(BaseModel):
    recipe: str 


class GeneratedRecipe(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=255)
    cuisine: str = Field(min_length=1)
    content: str = Field(min_length=1)
