# Architecture Documentation

## System Overview

This is a multi-agent AI system for personalized meal planning and nutrition optimization. The system uses Google's Gemini API as the LLM backend and implements a pipeline architecture where specialized agents collaborate to generate weekly meal plans.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        FastAPI Server                           │
│                     (src/api/main.py)                           │
├─────────────────────────────────────────────────────────────────┤
│                         API Routes                              │
│  /plan  /plan/natural  /plan/profile  /profiles/suggest  /health│
├─────────────────────────────────────────────────────────────────┤
│                        MainAgent                                │
│                  (Orchestration Layer)                          │
├─────────────────────────────────────────────────────────────────┤
│                    Agent Pipeline                               │
│  ┌──────────────┐  ┌──────────────┐                             │
│  │ Nutritionist │  │    Budget    │  (Parallel Evaluation)      │
│  │    Agent     │  │    Agent     │                             │
│  └──────────────┘  └──────────────┘                             │
│          │                │                                     │
│          └───────┬────────┘                                     │
│                  ▼                                              │
│         ┌──────────────┐                                        │
│         │   Curator    │  (LLM-based Selection)                 │
│         │    Agent     │                                        │
│         └──────────────┘                                        │
│                  │                                              │
│                  ▼                                              │
│         ┌──────────────┐                                        │
│         │  Scheduler   │  (Weekly Plan Generation)              │
│         │    Agent     │                                        │
│         └──────────────┘                                        │
├─────────────────────────────────────────────────────────────────┤
│                     Supporting Services                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐                 │
│  │    RAG     │  │   Price    │  │  Logging   │                 │
│  │   System   │  │  Service   │  │  Metrics   │                 │
│  └────────────┘  └────────────┘  └────────────┘                 │
└─────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
src/
├── agent/                  # Multi-agent system
│   ├── core.py            # BaseAgent class and LLM utilities
│   ├── main_agent.py      # MainAgent orchestrator
│   ├── nutrition_agent.py # Nutritional evaluation
│   ├── budget_agent.py    # Budget constraint handling
│   ├── curator_agent.py   # Recipe selection with LLM
│   ├── scheduler_agent.py # Weekly schedule building
│   ├── tools.py           # Tool classes for agents
│   └── prompts.py         # Version-controlled prompts
├── api/                    # REST API layer
│   ├── main.py            # FastAPI application
│   ├── routes.py          # API endpoints
│   └── models.py          # Pydantic request/response models
├── scrapers/               # Price data collection
│   ├── base_scraper.py    # Abstract scraper interface
│   ├── ah_scraper.py      # Albert Heijn scraper
│   ├── colruyt_scraper.py # Colruyt scraper
│   ├── carrefour_scraper.py # Carrefour scraper
│   ├── delhaize_scraper.py # Delhaize scraper
│   └── price_service.py   # Price aggregation service
├── rag/                    # Recipe retrieval system
│   └── retriever.py       # RAG implementation
├── monitoring/             # Observability
│   ├── logging.py         # Structured logging
│   ├── metrics.py         # Prometheus metrics
│   └── tracer.py          # Distributed tracing
└── utils/                  # Shared utilities
    └── config.py          # Configuration management
```

## Agent Pipeline Details

### 1. MainAgent (Orchestrator)

The MainAgent coordinates the entire pipeline. It handles three entry points:

- `run(user_request)` - Structured request with explicit parameters
- `run_with_natural_language(message)` - Natural language input that gets matched to a profile
- `run_with_profile_id(profile_id)` - Predefined user profile selection

### 2. NutritionistAgent

Evaluates each recipe based on nutritional criteria:

- Calorie range (400-700 per meal is optimal)
- Protein content (minimum 25g per meal)
- Carbohydrate and fat limits
- Overall nutritional balance score (0.0 to 1.0)

### 3. BudgetAgent

Evaluates recipes against budget constraints:

- Calculates daily budget from weekly total
- Scores recipes based on cost vs budget ratio
- Handles household size scaling
- Uses IngredientPriceCalculator for real costs

### 4. RecipeCuratorAgent

Selects optimal recipes using weighted scoring:

- Combines nutrition score (weight: 0.4) and budget score (weight: 0.6)
- Uses LLM to make intelligent selections based on user preferences
- Falls back to tool-based selection if LLM call fails
- Returns top 7-14 recipes for the week

### 5. SchedulerAgent

Builds the final weekly meal plan:

- Distributes selected meals across 7 days
- Assigns meals to breakfast, lunch, dinner slots
- Generates consolidated shopping list
- Calculates total weekly cost

## Data Flow

```
User Request
     │
     ▼
┌─────────────────┐
│    MainAgent    │
│  - Parse input  │
│  - Load recipes │
│  - Match profile│
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ NutritionAgent  │     │   BudgetAgent   │
│ - Score calories│     │ - Score cost    │
│ - Check protein │     │ - Check budget  │
│ - Rate balance  │     │ - Scale for size│
└────────┬────────┘     └────────┬────────┘
         │                       │
         └───────────┬───────────┘
                     │
                     ▼
         ┌─────────────────────┐
         │    CuratorAgent     │
         │ - Combine scores    │
         │ - Apply preferences │
         │ - Select best meals │
         └──────────┬──────────┘
                    │
                    ▼
         ┌─────────────────────┐
         │   SchedulerAgent    │
         │ - Build weekly plan │
         │ - Create shopping   │
         │ - Calculate totals  │
         └──────────┬──────────┘
                    │
                    ▼
              Final Response
```

## Tool Classes

### NutritionTools

Methods for nutritional evaluation:

- `evaluate(recipe, target_calories, protein_min, carbs_max, fat_max)` - Returns score and reason

### BudgetTools

Methods for budget management:

- `evaluate(recipe, weekly_budget, household_size)` - Returns score and cost info
- `calculate_recipe_cost(recipe)` - Calculates cost from ingredients

### RecipeTools

Methods for recipe filtering and selection:

- `select(meals, preferences, count)` - Selects top meals based on preferences
- `filter_by_restrictions(meals, dietary_restrictions, allergies, max_prep_time)` - Filters by criteria

### ScheduleTools

Methods for schedule building:

- `build(meals, meals_per_day, household_size)` - Builds weekly plan with shopping list

### IngredientPriceCalculator

Methods for ingredient pricing:

- `get_ingredient_cost(ingredient, grams)` - Gets price info for ingredient
- `calculate_recipe_cost(ingredients, servings)` - Calculates total recipe cost

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/plan` | POST | Create meal plan from structured request |
| `/api/plan/natural` | POST | Create meal plan from natural language |
| `/api/plan/profile` | POST | Create meal plan using predefined profile |
| `/api/profiles` | GET | List available user profiles |
| `/api/profiles/suggest` | POST | Get profile suggestions (asks user to choose) |
| `/api/ingredient/{name}` | GET | Get ingredient price information |
| `/api/recipe/cost` | POST | Calculate recipe cost from ingredients |
| `/api/health` | GET | Health check endpoint |
| `/metrics` | GET | Prometheus metrics endpoint |

## User Profiles

The system includes five predefined profiles:

| Profile ID | Target Audience | Calories | Budget | Key Features |
|------------|-----------------|----------|--------|--------------|
| common_person | General (default) | 2000 | 80 EUR | Balanced, healthy, variety |
| student_budget | Students | 2000 | 50 EUR | Quick, cheap meals |
| fitness_enthusiast | Athletes | 2800 | 110 EUR | High protein |
| vegetarian_single | Vegetarians | 1800 | 65 EUR | No meat |
| weight_loss | Dieters | 1500 | 70 EUR | Low calorie, low carb |

**Note:** The `common_person` profile is used as the default when no specific profile matches a natural language request.

## Prompt Versioning

Prompts are version-controlled in `src/agent/prompts.py`:

```python
PROMPTS = {
    "v1.0": {
        "system": {
            "nutritionist": "...",
            "budget": "...",
            "curator": "...",
            "scheduler": "..."
        }
    },
    "v1.1": { ... },
    "latest": "v1.1"
}
```

Use `get_prompt(version)` to load prompts by version.

## Price Service Architecture

The PriceService aggregates prices from multiple Belgian supermarkets:

```
┌────────────────────────────────────────────────┐
│                 PriceService                    │
│          (Aggregation + Caching)                │
├────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐       │
│  │   AH     │ │ Colruyt  │ │ Carrefour│       │
│  │ Scraper  │ │ Scraper  │ │ Scraper  │       │
│  └──────────┘ └──────────┘ └──────────┘       │
│                     │                          │
│                     ▼                          │
│              ┌──────────┐                      │
│              │  Redis   │ (Optional Cache)     │
│              │  Cache   │                      │
│              └──────────┘                      │
└────────────────────────────────────────────────┘
```

## Monitoring and Observability

### Logging

Structured logging via `AgentLogger` class:

- JSON format for production
- Console format for development
- Log levels: DEBUG, INFO, WARNING, ERROR

### Metrics

Prometheus metrics for monitoring:

- `agent_requests_total` - Counter for total requests by status
- `agent_duration_seconds` - Histogram for request duration
- `agent_active_requests` - Gauge for concurrent requests

### Tracing

OpenTelemetry integration for distributed tracing (optional).

## Error Handling

The system implements multiple error handling strategies:

1. **Input Validation** - Pydantic validators reject invalid requests
2. **LLM Fallback** - CuratorAgent falls back to tool-based selection if LLM fails
3. **Price Estimation** - Unknown ingredients get estimated prices
4. **Graceful Degradation** - Missing optional data uses defaults

## Testing Strategy

```
tests/
├── unit/                  # Unit tests for individual components
│   ├── test_agent.py     # Agent core tests
│   └── test_tools.py     # Tool class tests
├── integration/           # Integration tests
│   └── test_api.py       # API endpoint tests
└── e2e/                   # End-to-end tests (requires API key)
```

Run tests with pytest:

```bash
pytest tests/unit/         # Fast, no API calls
pytest tests/integration/  # Requires app running
pytest -m e2e             # Requires real Gemini API
```

## Configuration

Environment variables in `.env`:

| Variable | Required | Description |
|----------|----------|-------------|
| GEMINI_API_KEY | Yes | Google Gemini API key |
| DATABASE_URL | No | Database connection string |
| REDIS_URL | No | Redis URL for caching |
| LOG_LEVEL | No | Logging level (default: INFO) |
| ENABLE_METRICS | No | Enable Prometheus metrics |

## Deployment

The system can be deployed using Docker:

```bash
docker-compose up -d
```

This starts:
- FastAPI application on port 8000
- Redis for caching (optional)
- Prometheus for metrics (optional)

## Future Improvements

Potential enhancements for the system:

- Add more supermarket scrapers for better price coverage
- Implement user authentication and saved preferences
- Add recipe image generation with AI
- Create mobile app frontend
- Add meal prep instructions and timing
- Implement ingredient substitution suggestions
