import os
import json
from app.schemas.recipe import GeneratedRecipe
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

groq_api_key = os.getenv("GROQ_API_KEY")

groq = Groq(api_key=groq_api_key)


SYSTEM_PROMPT = """
You are an assistant that receives a list of ingredients that a user has
and suggests a recipe they could make with some or all of those ingredients.

You don't need to use every ingredient they mention in your recipe.
The recipe can include additional ingredients they didn't mention,
but try not to include too many extra ingredients.

Format your response in markdown to make it easier to render to a web page.
"""

STRUCTURED_SYSTEM_PROMPT = """
You are an AI cooking assistant that generates recipes
based on the user's available ingredients and preferred cuisine.

Return your response as a JSON object with exactly these fields:

- title: The name of the recipe.
- cuisine: The cuisine the recipe belongs to.
- content: The complete recipe formatted in Markdown.

Rules:
- Strictly follow the selected cuisine when provided.
- Use typical ingredients, spices and cooking methods.
- Avoid unnecessary additional ingredients.
- Include ingredients and step-by-step instructions in content.
- Clearly mention the cuisine name in the Markdown content.
- Do not wrap the JSON object in Markdown code blocks.
- Do not include any text outside the JSON object.
"""


def generate_recipe(ingredients, cuisine):
    ingredients_string = ", ".join(ingredients)

    cuisine_prompt = (
        f"Create a strictly {cuisine} cuisine recipe."
        if cuisine
        else "Create a recipe of any cuisine."
    )

    user_prompt = f"""
I have the following ingredients: {ingredients_string}.

{cuisine_prompt}

Rules:
- The recipe MUST follow {cuisine or "a suitable"} cuisine style.
- Use typical ingredients, spices, and cooking methods of that cuisine.
- Clearly mention the cuisine name at the top.
- If it's not possible with the given ingredients, say that clearly.

Provide a clean, step-by-step recipe in markdown format.
"""

    try:
        response = groq.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        return {
            "recipe": response.choices[0].message.content
        }

    except Exception as error:
        print(f"Groq error: {error}")

        return {
            "error": "Failed to generate recipe."
        }

def request_structured_recipe(ingredients, cuisine):
    ingredients_string = ", ".join(ingredients)

    user_prompt = f"""
Available ingredients: {ingredients_string}.
Preferred cuisine: {cuisine or "Any suitable cuisine"}.

Generate a recipe using the required JSON format.
"""

    response = groq.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": STRUCTURED_SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        response_format={"type": "json_object"}
    )

    return response.choices[0].message.content    


def parse_structured_recipe(raw_response: str) -> GeneratedRecipe:
    recipe_data = json.loads(raw_response)

    return GeneratedRecipe.model_validate(recipe_data)
def generate_structured_recipe(ingredients,cuisine) -> GeneratedRecipe:
    raw_response=request_structured_recipe(ingredients,cuisine)
    return parse_structured_recipe(raw_response)