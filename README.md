# 🍳 Chef Claude — AI Recipe Generator

Chef Claude is a full-stack AI-powered web application that generates personalized recipes based on available ingredients and optional cuisine preferences. It combines a React frontend with a FastAPI backend and Groq-powered recipe generation.

The project is currently being extended with MySQL-based persistent recipe storage.

---

## 🚀 Features

- 🥗 Dynamically add and remove ingredients
- 🛡️ Prevent duplicate ingredients using case-insensitive validation
- 🌍 Select a preferred cuisine or generate a recipe without a cuisine preference
- 🤖 Generate personalized recipes using Groq API and GPT-OSS 120B
- 🎯 Use cuisine-specific prompt engineering to guide AI responses
- 📜 Render Markdown recipes, including GitHub Flavored Markdown tables
- ⏳ Display a loading indicator during recipe generation
- ⚡ Automatically scroll to generated recipes
- 🌙 Toggle dark mode with preferences persisted in localStorage
- 📱 Responsive user interface
- 🔐 Keep the Groq API key on the backend

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React.js (Vite) |
| Styling | CSS |
| Backend | Python 3.12, FastAPI |
| API server | Uvicorn |
| Data validation | Pydantic |
| AI integration | Groq Python SDK |
| AI model | `openai/gpt-oss-120b` |
| Markdown rendering | react-markdown, remark-gfm |
| Configuration | python-dotenv |
| Database | MySQL (configured; backend integration pending) |
| Version control | Git, GitHub |

**Planned technologies:** SQLAlchemy, PyMySQL and React Router for persistent recipe storage and navigation.

---

## 🏗️ Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B -->|POST /api/recipe| C[FastAPI Backend]
    C --> D[Pydantic Validation]
    D --> E[Recipe Service]
    E --> F[Groq API - GPT-OSS 120B]
    F --> E
    E -->|Recipe response| C
    C -->|JSON response| B
    B --> G[Markdown Recipe Display]
    C -. Planned integration .-> H[SQLAlchemy + PyMySQL]
    H -. Planned connection .-> I[(MySQL)]
```

The frontend communicates with FastAPI through a REST API. The backend handles request validation, prompt construction and communication with Groq. Database integration is planned and is not yet part of the active request flow.

---

## 📂 Project Structure

```text
chef_claude/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── api.js
│   │   ├── Cheff.jsx
│   │   ├── Cheff.css
│   │   ├── ClaudeRecipe.jsx
│   │   ├── IngredientsList.jsx
│   │   └── index.jsx
│   ├── eslint.config.js
│   ├── index.html
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── recipe.py
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── recipe.py
│   │   └── services/
│   │       ├── __init__.py
│   │       └── recipe_service.py
│   ├── .env.example
│   └── requirements.txt
├── docs/
│   └── database-setup.md
├── .gitignore
└── README.md
```

This is a simplified structure showing the main project files. Local `.env`, virtual environment and dependency directories are excluded from the tree.

---

## ⚙️ How It Works

1. The user adds available ingredients and optionally selects a cuisine.
2. React sends the ingredients and cuisine to the FastAPI recipe endpoint.
3. Pydantic validates the request payload.
4. The API router delegates recipe generation to the recipe service.
5. The service constructs a cuisine-aware prompt and calls the Groq API.
6. GPT-OSS 120B generates a recipe in Markdown format.
7. FastAPI returns the recipe as a JSON response.
8. React renders the recipe using react-markdown and remark-gfm.

---

## 📡 API Endpoints

### Currently implemented

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check whether the backend is running |
| POST | `/api/recipe` | Generate an AI-powered recipe |

### Generate a Recipe

**Request:** `POST /api/recipe`

```json
{
  "ingredients": ["Eggs", "Tomato", "Onion", "Garlic"],
  "cuisine": "Indian"
}
```

The `cuisine` field is optional and defaults to an empty string.

**Example response:**

```json
{
  "recipe": "# Masala Egg Curry\n\n**Cuisine:** Indian\n\n## Ingredients\n..."
}
```

The recipe content varies with the input and AI response. Invalid request types are rejected by FastAPI with HTTP 422.

Interactive API documentation is available at `http://127.0.0.1:8000/docs` when the backend is running.

---

## 📋 Prerequisites

- Node.js and npm
- Python 3.12 (recommended; development environment uses Python 3.12.10)
- Git
- Groq API key from [Groq Console](https://console.groq.com/keys)
- MySQL Server and a MySQL client for the upcoming database functionality

---

## 🔑 Environment Setup

Clone the repository:

```bash
git clone https://github.com/l0keshbabu/chef_claude.git
cd chef_claude
```

Create `backend/.env` using `backend/.env.example` as a template:

```dotenv
# Groq configuration
GROQ_API_KEY=your_groq_api_key

# MySQL configuration
DB_HOST=localhost
DB_PORT=3306
DB_USER=chef_claude_app
DB_PASSWORD=your_database_password
DB_NAME=chef_claude
```

Replace placeholders with your actual credentials. The database variables are prepared for upcoming SQLAlchemy integration and are not required for the current recipe-generation endpoint.

Never commit actual API keys or database passwords. The frontend does not need a Groq API key.

---

## 🗄️ Database Setup

MySQL has been selected for persistent recipe storage. The following setup has been completed in the local development environment:

- Dedicated `chef_claude` database with `utf8mb4` character encoding
- Dedicated local application account instead of the root account
- Limited SELECT, INSERT, DELETE and CREATE privileges
- Positive and negative database permission tests
- Environment variable configuration and safe configuration template

Follow the [MySQL Database Setup Guide](docs/database-setup.md) to reproduce the setup.

**Current status:** MySQL infrastructure is ready. Python-to-MySQL connectivity, SQLAlchemy models, saved recipe APIs and the saved recipes UI are not yet implemented.

---

## ▶️ Run the Project

### 1. Start the FastAPI backend

From the project root, open a terminal:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment on Windows (Command Prompt):

```bat
venv\Scripts\activate.bat
```

On Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source venv/bin/activate
```

Install dependencies and start the development server:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

- Backend: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs

### 2. Start the React frontend

Open a second terminal from the project root:

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:3000

Keep both servers running. The backend is configured to allow requests from the local React development origin through CORS.

---

## 💡 Example Use Case

- **Ingredients:** Eggs, Tomato, Onion, Garlic
- **Cuisine:** Indian
- **Possible output:** Masala Egg Curry with ingredients, preparation instructions and cooking steps.

---

## 🧪 Testing and Verification

The following checks have been performed during development:

- Backend startup and root endpoint response
- Valid recipe-generation requests through Swagger UI
- Invalid request payload validation (HTTP 422)
- End-to-end recipe generation from the React frontend
- Markdown table rendering
- MySQL application account authentication and authorization
- Allowed and denied database operations
- Environment variable loading without printing secrets

These are manual development checks, not a claim of comprehensive automated test coverage.

---

## 📈 Development Roadmap — Saved Recipes

| Chunk | Milestone | Status |
|---|---|---|
| 1 | Modularize FastAPI backend using routers, schemas and services | ✅ Completed |
| 2 | MySQL setup, privileges, configuration and documentation | 🟡 Documentation finalization |
| 3 | SQLAlchemy and PyMySQL database connectivity | ⏳ Planned |
| 4 | Recipe database model | ⏳ Planned |
| 5 | Structured AI recipe responses | ⏳ Planned |
| 6 | Save Recipe API | ⏳ Planned |
| 7 | Retrieve saved recipes APIs | ⏳ Planned |
| 8 | Delete Recipe API | ⏳ Planned |
| 9 | Save Recipe button integration | ⏳ Planned |
| 10 | Saved Recipes page and routing | ⏳ Planned |
| 11 | Testing, responsiveness and final cleanup | ⏳ Planned |

### Planned Saved Recipe Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/recipes` | Save a generated recipe |
| GET | `/api/recipes` | List saved recipes |
| GET | `/api/recipes/{id}` | View a saved recipe |
| DELETE | `/api/recipes/{id}` | Delete a saved recipe |

These endpoints are proposed and are not currently available.

### Future Enhancements

- Persistent recipe history with duplicate prevention
- Search and filter saved recipes
- Voice input for ingredients
- Smart cuisine suggestions
- User authentication and recipe ownership before public multi-user deployment
- Improved API error handling and automated tests

---

## 📌 Key Technical Highlights

- Full-stack architecture with separate frontend and backend
- REST API integration between React and FastAPI
- Modular backend using APIRouter, Pydantic schemas and a service layer
- Server-side LLM integration and cuisine-aware prompt engineering
- CORS configuration for local frontend-backend communication
- Environment-based configuration and Git secret protection
- MySQL access control using the Principle of Least Privilege
- Reusable React components and responsive UI design
- Incremental development with meaningful Conventional Commits

---

## 👨‍💻 Author

**Lokesh Babu Katta**

[GitHub](https://github.com/l0keshbabu)

---

## ⭐ Conclusion

Chef Claude demonstrates how modern frontend development, Python backend services and generative AI can be combined to build a practical application. The project is evolving toward persistent recipe management using a relational database while emphasizing modular architecture, secure configuration and maintainability.
