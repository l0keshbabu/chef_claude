from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.recipe import router as recipe_router
app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipe_router)

@app.get("/")    
def root():
    return {"message":"Chef Claude API is running!"}
