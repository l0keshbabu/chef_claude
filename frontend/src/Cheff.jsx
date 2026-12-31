import "./Cheff.css";
import chefimg from "./assets/images/cheff/chef1.png";
import React, { useRef } from "react";
import ClaudeRecipe from "./ClaudeRecipe";
import IngredientsList from "./IngredientsList";
import { getRecipeFromBackend } from "./api";
//==========================Cheff components start==========================
const Header = ({ theme, toggleTheme }) => {
  const isDark = theme === "dark";

  return (
    <header className="app-header">
      <div className="header-inner">
        <div className="header-brand">
          <img src={chefimg} alt="chef logo" className="chef_logo" />
          <h1>Chef Claude</h1>
        </div>

        <div className="header-actions">
          <button
            type="button"
            className="theme-toggle"
            onClick={toggleTheme}
            aria-label={
              isDark ? "Switch to light mode" : "Switch to dark mode"
            }
            aria-pressed={isDark}
            title={isDark ? "Switch to light mode" : "Switch to dark mode"}
          >
            <span className="theme-icon" aria-hidden="true">
              {isDark ? (
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <circle cx="12" cy="12" r="4" />
                  <path d="M12 2v2" />
                  <path d="M12 20v2" />
                  <path d="m4.93 4.93 1.41 1.41" />
                  <path d="m17.66 17.66 1.41 1.41" />
                  <path d="M2 12h2" />
                  <path d="M20 12h2" />
                  <path d="m6.34 17.66-1.41 1.41" />
                  <path d="m19.07 4.93-1.41 1.41" />
                </svg>
              ) : (
                <svg
                  width="18"
                  height="18"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z" />
                </svg>
              )}
            </span>
          </button>
        </div>
      </div>
    </header>
  );
};
const cuisineOptions = [
  { name: "Indian", emoji: "🍛" },
  { name: "Chinese", emoji: "🥡" },
  { name: "Italian", emoji: "🍕" },
  { name: "Mexican", emoji: "🌮" },
  { name: "Japanese", emoji: "🍣" },
  { name: "Mediterranean", emoji: "🥗" },
  { name: "American", emoji: "🍔" },
  { name: "Thai", emoji: "🍜" },
];
const MainForm = () => {
  const [ingredients, setingredients] = React.useState([]);
  const [duplicateMessage, setDuplicateMessage] = React.useState("");
  const [showDuplicate, setShowDuplicate] = React.useState(false);
  const [recipe, setrecipe] = React.useState("");
  const [cuisine, setCuisine] = React.useState("");
  const recipeSection = React.useRef(null);
  const [isLoading, setIsLoading] = React.useState(false);
  const recipeRequestInProgress = React.useRef(false);
  const [hasGeneratedRecipe, setHasGeneratedRecipe] = React.useState(false);
  const [isCuisineMenuOpen, setIsCuisineMenuOpen] = React.useState(false);
  const cuisineSelectorRef = React.useRef(null);

  React.useEffect(() => {
    if (recipe && recipeSection.current) {
      recipeSection.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [recipe]);

  React.useEffect(() => {
    setHasGeneratedRecipe(false);
  }, [ingredients, cuisine]);

  React.useEffect(() => {
    if (!duplicateMessage) return;

    setShowDuplicate(true);

    const hideTimer = setTimeout(() => {
      setShowDuplicate(false);
    }, 3000);

    const removeTimer = setTimeout(() => {
      setDuplicateMessage("");
    }, 3500);

    return () => {
      clearTimeout(hideTimer);
      clearTimeout(removeTimer);
    };
  }, [duplicateMessage]);

  React.useEffect(() => {
    function handleOutsideClick(event) {
      if (
        cuisineSelectorRef.current &&
        !cuisineSelectorRef.current.contains(event.target)
      ) {
        setIsCuisineMenuOpen(false);
      }
    }

    document.addEventListener("mousedown", handleOutsideClick);

    return () => {
      document.removeEventListener("mousedown", handleOutsideClick);
    };
  }, []);

  function SubmitHandler(event) {
    event.preventDefault();

    const formData = new FormData(event.currentTarget);
    const rawIngredient = formData.get("Ingredient");
    const newIngredient = rawIngredient.trim().toLowerCase();

    if (newIngredient === "") return;

    event.currentTarget.elements.Ingredient.value = "";

    const alreadyExists = ingredients.some(
      (ingredient) => ingredient.toLowerCase() === newIngredient,
    );

    if (alreadyExists) {
      setDuplicateMessage(
        `"${newIngredient}" is already in your ingredient list.`,
      );
      setShowDuplicate(true);
      return;
    }

    setingredients((prevIngredients) => [...prevIngredients, newIngredient]);
  }
  function removeIngredient(index) {
    setingredients((prevIngredients) =>
      prevIngredients.filter((_, i) => i !== index),
    );
  }
  async function getRecipe() {
    if (recipeRequestInProgress.current) return;
    recipeRequestInProgress.current = true;
    setIsLoading(true);

    try {
      const recipeMarkdown = await getRecipeFromBackend(ingredients, cuisine);
      setrecipe(recipeMarkdown);
      setHasGeneratedRecipe(true);
    } catch (error) {
      console.error("Recipe generation failed:", error);
    } finally {
      recipeRequestInProgress.current = false;
      setIsLoading(false);
    }
  }

  return (
    <main>
      <form onSubmit={SubmitHandler}>
        <input type="text" placeholder="e.g. Eggs" name="Ingredient"></input>
       
        <div className="cuisine-selector" ref={cuisineSelectorRef}>
          <button
            type="button"
            className="cuisine-trigger"
            onClick={() => setIsCuisineMenuOpen((prev) => !prev)}
            aria-haspopup="listbox"
            aria-expanded={isCuisineMenuOpen}
          >
            <span className="cuisine-selected">
              {cuisine ? (
                <>
                  <span className="cuisine-emoji">
                    {
                      cuisineOptions.find((option) => option.name === cuisine)
                        ?.emoji
                    }
                  </span>
                  <span>{cuisine}</span>
                </>
              ) : (
                "Select Cuisine"
              )}
            </span>
            <span
              className={`cuisine-arrow ${isCuisineMenuOpen ? "open" : ""}`}
              aria-hidden="true"
            >
              ⌄
            </span>
          </button>
          
            <div
              className={`cuisine-menu ${isCuisineMenuOpen ? "open" : ""}`}
              role="listbox"
              aria-hidden={!isCuisineMenuOpen}
            >
              {cuisineOptions.map((option) => (
                <button
                  key={option.name}
                  type="button"
                  role="option"
                  tabIndex={isCuisineMenuOpen ? 0 : -1}
                  aria-selected={cuisine === option.name}
                  className={`cuisine-option ${
                    cuisine === option.name ? "selected" : ""
                  }`}
                  onClick={() => {
                    setCuisine(option.name);
                    setIsCuisineMenuOpen(false);
                  }}
                >
                  <span className="cuisine-emoji">{option.emoji}</span>
                  <span className="cuisine-name">{option.name}</span>

                  {cuisine === option.name && (
                    <span className="cuisine-check" aria-hidden="true">
                      ✓
                    </span>
                  )}
                </button>
              ))}
            </div>
          
        </div>
        <button>Add Ingredient</button>
      </form>
      {duplicateMessage && (
        <div
          className={`duplicate-message ${showDuplicate ? "show" : "hide"}`}
          role="alert"
        >
          <span className="duplicate-icon" aria-hidden="true">
            !
          </span>
          <span>{duplicateMessage}</span>
        </div>
      )}

      <IngredientsList
        ingredients={ingredients}
        removeIngredient={removeIngredient}
        getRecipe={getRecipe}
        recipeRef={recipeSection}
        isLoading={isLoading}
        hasGeneratedRecipe={hasGeneratedRecipe}
      />
      {recipe && <ClaudeRecipe recipe={recipe} />}
    </main>
  );
};
//==========================Cheff components End============================
export default function ChefClaude() {
  const [theme, setTheme] = React.useState(() => {
    try {
      return localStorage.getItem("chefClaudeTheme") || "light";
    } catch {
      return "light";
    }
  });
  React.useEffect(() => {
    document.body.setAttribute("data-theme", theme);

    try {
      localStorage.setItem("chefClaudeTheme", theme);
    } catch {
      // localStorage unavailable
    }
  }, [theme]);
  function toggleTheme() {
    setTheme((prevTheme) => (prevTheme === "light" ? "dark" : "light"));
  }
  return (
    <div>
      <Header theme={theme} toggleTheme={toggleTheme} />
      <MainForm />
    </div>
  );
}
