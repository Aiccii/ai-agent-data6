"""
API Routes for Meal Planning Service

This module defines all REST API endpoints for the meal planning system
"""

import time
from typing import List
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import Response

from src.api.models import (
    MealPlanRequest,
    MealPlanResponse,
    NaturalLanguageRequest,
    ProfileSelectRequest,
    ProfileSuggestionRequest,
    ProfilesResponse,
    ProfileSuggestionsResponse,
    RecipeCostResponse,
    HealthResponse,
    ErrorResponse,
    IngredientCost,
)
from src.agent.main_agent import MainAgent
from src.agent.tools import IngredientPriceCalculator
from src.monitoring.logging import AgentLogger
from src.monitoring.metrics import (
    get_metrics,
    get_metrics_content_type,
    agent_requests_total,
    agent_duration_seconds,
    agent_active_requests,
)

# Initialize logger and router
logger = AgentLogger("api")
router = APIRouter()

# Singleton instances
_agent = None
_price_calculator = None


def get_agent() -> MainAgent:
    """Get or create the main agent instance"""
    global _agent
    if _agent is None:
        logger.info("initializing_main_agent")
        _agent = MainAgent()
    return _agent


def get_price_calculator() -> IngredientPriceCalculator:
    """Get or create the price calculator instance"""
    global _price_calculator
    if _price_calculator is None:
        _price_calculator = IngredientPriceCalculator()
    return _price_calculator


@router.post(
    "/plan",
    response_model=MealPlanResponse,
    responses={
        200: {"description": "Meal plan created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid request parameters"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Create meal plan from structured request",
    description="""
    Create a personalized weekly meal plan based on structured input parameters

    This endpoint accepts detailed parameters like calories, budget, and dietary
    restrictions to generate a customized meal plan with nutrition analysis
    and shopping list
    """,
)
async def create_meal_plan(request: MealPlanRequest):
    start_time = time.time()
    agent_active_requests.inc()

    logger.info(
        "meal_plan_request",
        calories=request.calories,
        budget=request.budget,
        household_size=request.household_size,
    )

    try:
        user_request = {
            "user_request": request.user_request,
            "calories": request.calories,
            "budget": request.budget,
            "household_size": request.household_size,
            "preferences": request.preferences or {},
        }

        if request.dietary_restrictions:
            user_request["dietary_restrictions"] = request.dietary_restrictions
        if request.max_prep_time:
            user_request["max_prep_time"] = request.max_prep_time
        if request.profile_id:
            user_request["profile_id"] = request.profile_id

        result = get_agent().run(user_request)

        duration = time.time() - start_time
        agent_requests_total.labels(status="success", agent_type="meal_planner").inc()
        agent_duration_seconds.labels(agent_type="meal_planner").observe(duration)

        logger.info(
            "meal_plan_success",
            duration_ms=round(duration * 1000, 2),
            meals_count=len(result.get("selected_meals", [])),
        )

        return MealPlanResponse(**result)

    except Exception as e:
        duration = time.time() - start_time
        agent_requests_total.labels(status="error", agent_type="meal_planner").inc()

        logger.error(
            "meal_plan_failed",
            error_type=type(e).__name__,
            error_message=str(e),
            duration_ms=round(duration * 1000, 2),
        )

        raise HTTPException(status_code=500, detail=str(e))

    finally:
        agent_active_requests.dec()


@router.post(
    "/plan/natural",
    response_model=MealPlanResponse,
    responses={
        200: {"description": "Meal plan created successfully"},
        400: {"model": ErrorResponse, "description": "Invalid message"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Create meal plan from natural language",
    description="""
    Create a meal plan by describing your needs in natural language

    The system will automatically match your request to the best user profile
    and generate a personalized meal plan

    Example: "I am a student on a tight budget looking for quick healthy meals"
    """,
)
async def create_meal_plan_natural(request: NaturalLanguageRequest):
    start_time = time.time()
    agent_active_requests.inc()

    logger.info("natural_language_request", message_length=len(request.message))

    try:
        result = get_agent().run_with_natural_language(request.message)

        duration = time.time() - start_time
        agent_requests_total.labels(status="success", agent_type="meal_planner_natural").inc()
        agent_duration_seconds.labels(agent_type="meal_planner_natural").observe(duration)

        matched_profile = result.get("matched_profile", {})
        logger.info(
            "natural_language_success",
            duration_ms=round(duration * 1000, 2),
            matched_profile=matched_profile.get("id", "unknown"),
        )

        return MealPlanResponse(**result)

    except Exception as e:
        duration = time.time() - start_time
        agent_requests_total.labels(status="error", agent_type="meal_planner_natural").inc()

        logger.error(
            "natural_language_failed",
            error_type=type(e).__name__,
            error_message=str(e),
            duration_ms=round(duration * 1000, 2),
        )

        raise HTTPException(status_code=500, detail=str(e))

    finally:
        agent_active_requests.dec()


@router.post(
    "/plan/profile",
    response_model=MealPlanResponse,
    responses={
        200: {"description": "Meal plan created successfully"},
        404: {"model": ErrorResponse, "description": "Profile not found"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Create meal plan using predefined profile",
    description="""
    Create a meal plan using one of the predefined user profiles

    Available profiles:
    - common_person: General balanced diet (default, EUR 80/week)
    - student_budget: Budget-conscious student meals
    - fitness_enthusiast: High-protein fitness meals
    - vegetarian_single: Vegetarian meals for one person
    - weight_loss: Low-calorie weight loss meals
    """,
)
async def create_meal_plan_by_profile(request: ProfileSelectRequest):
    start_time = time.time()
    agent_active_requests.inc()

    logger.info("profile_request", profile_id=request.profile_id)

    try:
        result = get_agent().run_with_profile_id(request.profile_id, request.additional_preferences)

        duration = time.time() - start_time
        agent_requests_total.labels(status="success", agent_type="meal_planner_profile").inc()
        agent_duration_seconds.labels(agent_type="meal_planner_profile").observe(duration)

        logger.info(
            "profile_request_success",
            profile_id=request.profile_id,
            duration_ms=round(duration * 1000, 2),
        )

        return MealPlanResponse(**result)

    except ValueError as e:
        logger.warning("profile_not_found", profile_id=request.profile_id, error=str(e))
        raise HTTPException(status_code=404, detail=str(e))

    except Exception as e:
        duration = time.time() - start_time
        agent_requests_total.labels(status="error", agent_type="meal_planner_profile").inc()

        logger.error(
            "profile_request_failed",
            profile_id=request.profile_id,
            error_type=type(e).__name__,
            error_message=str(e),
            duration_ms=round(duration * 1000, 2),
        )

        raise HTTPException(status_code=500, detail=str(e))

    finally:
        agent_active_requests.dec()


@router.get(
    "/profiles",
    response_model=ProfilesResponse,
    responses={
        200: {"description": "List of available profiles"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Get available user profiles",
    description="""
    Retrieve all available predefined user profiles

    Each profile contains settings for calories, budget, dietary restrictions,
    and other preferences that can be used to generate meal plans
    """,
)
async def get_profiles():
    logger.info("get_profiles_request")

    try:
        profiles = get_agent().get_available_profiles()
        logger.info("get_profiles_success", count=len(profiles))
        return ProfilesResponse(profiles=profiles)

    except Exception as e:
        logger.error("get_profiles_failed", error_type=type(e).__name__, error_message=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/profiles/suggest",
    response_model=ProfileSuggestionsResponse,
    responses={
        200: {"description": "Profile suggestions returned"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Get profile suggestions for a request",
    description="""
    Analyze a natural language request and suggest matching profiles.

    Returns a list of suggested profiles with confidence scores.
    The user can then choose a profile or use the default (common_person).

    This endpoint does NOT auto-select a profile - it asks the user to choose.
    """,
)
async def suggest_profiles(request: ProfileSuggestionRequest):
    logger.info("profile_suggestion_request", message_length=len(request.message))

    try:
        from src.agent.profile_matcher import suggest_profiles as get_suggestions

        result = get_suggestions(request.message)

        # Build response message
        if result["requires_selection"] and result["suggestions"]:
            top_match = result["suggestions"][0]
            message = (
                f"Based on your request, I found {len(result['suggestions'])} matching profile(s). "
                f"The best match is '{top_match['profile']['name']}' "
                f"(confidence: {top_match['confidence']:.0%}). "
                f"Would you like to use this profile, choose another, or use the default 'Common Person' profile?"
            )
        else:
            message = (
                "No specific profile matches your request. "
                "I'll use the 'Common Person' profile with balanced settings (EUR 80/week budget). "
                "You can also choose a specific profile from the list."
            )

        logger.info(
            "profile_suggestion_success",
            suggestion_count=len(result["suggestions"]),
            requires_selection=result["requires_selection"],
        )

        return ProfileSuggestionsResponse(
            suggestions=result["suggestions"],
            default_profile=result["default_profile"],
            requires_selection=result["requires_selection"],
            message=message,
        )

    except Exception as e:
        logger.error(
            "profile_suggestion_failed",
            error_type=type(e).__name__,
            error_message=str(e),
        )
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/ingredient/{ingredient}",
    response_model=IngredientCost,
    responses={
        200: {"description": "Ingredient price information"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Get ingredient price",
    description="""
    Get price information for a specific ingredient

    Returns price per gram, typical serving size, and category
    If the ingredient is not in the database, an estimated price is returned
    """,
)
async def get_ingredient_price(
    ingredient: str,
    grams: float = Query(
        default=None,
        ge=1,
        le=10000,
        description="Amount in grams (uses typical serving if not provided)",
    ),
):
    logger.debug("ingredient_price_request", ingredient=ingredient, grams=grams)

    try:
        calc = get_price_calculator()
        result = calc.get_ingredient_cost(ingredient, grams)
        return result

    except Exception as e:
        logger.error("ingredient_price_failed", ingredient=ingredient, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/recipe/cost",
    response_model=RecipeCostResponse,
    responses={
        200: {"description": "Recipe cost calculated"},
        400: {"model": ErrorResponse, "description": "Invalid ingredients list"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
    },
    summary="Calculate recipe cost",
    description="""
    Calculate the total cost for a recipe based on its ingredients

    Returns total cost, cost per serving, and a breakdown by ingredient
    """,
)
async def calculate_recipe_cost(ingredients: List[str]):
    logger.debug("recipe_cost_request", ingredient_count=len(ingredients))

    if not ingredients:
        raise HTTPException(status_code=400, detail="At least one ingredient is required")

    try:
        calc = get_price_calculator()
        result = calc.calculate_recipe_cost(ingredients)
        return result

    except Exception as e:
        logger.error("recipe_cost_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Check if the API is running and healthy",
)
async def health_check():
    return HealthResponse(status="healthy", version="1.0.0")


@router.get(
    "/metrics",
    summary="Prometheus metrics",
    description="Prometheus-compatible metrics endpoint for monitoring",
)
async def metrics():
    return Response(content=get_metrics(), media_type=get_metrics_content_type())


@router.get(
    "/thoughts",
    summary="Get agent thought process",
    description="Get the thought process from the last meal plan generation",
)
async def get_thoughts():
    """Get the thought process from the last run"""
    agent = get_agent()
    return {"thoughts": agent.get_thought_process()}


@router.get(
    "/thoughts/formatted",
    summary="Get formatted thought process",
    description="Get a human-readable formatted version of agent thoughts",
)
async def get_formatted_thoughts():
    """Get formatted thought process"""
    agent = get_agent()
    return {"formatted": agent.get_formatted_thoughts()}


@router.post(
    "/database/init",
    summary="Initialize database from JSON files",
    description="Import recipes, profiles, and ingredients from JSON files into the database",
)
async def init_database():
    """Initialize database with data from JSON files"""
    agent = get_agent()

    if not agent.db_service or not agent.db_service.is_connected():
        raise HTTPException(
            status_code=503,
            detail="Database not connected - check DATABASE_URL environment variable",
        )

    try:
        results = agent.db_service.import_all_from_json()
        return {"status": "success", "imported": results}
    except Exception as e:
        logger.error("database_init_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/database/status",
    summary="Check database connection status",
    description="Check if the database is connected and get basic stats",
)
async def database_status():
    """Check database connection status"""
    agent = get_agent()

    if not agent.db_service:
        return {"connected": False, "message": "Database service not initialized"}

    connected = agent.db_service.is_connected()

    if connected:
        try:
            recipes = len(agent.db_service.get_all_recipes())
            profiles = len(agent.db_service.get_all_profiles())
            return {"connected": True, "recipes_count": recipes, "profiles_count": profiles}
        except Exception as e:
            return {"connected": True, "error": str(e)}

    return {"connected": False, "message": "Database not connected"}


@router.get(
    "/plans/recent",
    summary="Get recent meal plans",
    description="Get the most recent meal plans from the database",
)
async def get_recent_plans(limit: int = Query(default=10, ge=1, le=50)):
    """Get recent meal plans"""
    agent = get_agent()

    if not agent.db_service or not agent.db_service.is_connected():
        raise HTTPException(status_code=503, detail="Database not connected")

    try:
        plans = agent.db_service.get_recent_meal_plans(limit)
        return {"plans": plans}
    except Exception as e:
        logger.error("get_plans_failed", error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
