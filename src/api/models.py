"""
Pydantic Models for Meal Planning API

This module contains all request and response models with validation
"""

from pydantic import BaseModel, Field, field_validator
from typing import List, Dict, Optional, Any


# Request Models


class MealPlanRequest(BaseModel):
    """Request model for creating a meal plan with structured input"""

    user_request: str = Field(
        default="",
        description="Natural language description of meal planning needs",
        examples=["I want healthy meals for the week"],
    )
    calories: int = Field(
        default=2000, ge=1000, le=5000, description="Daily calorie target between 1000 and 5000"
    )
    budget: float = Field(
        default=50.0, ge=10.0, le=500.0, description="Weekly budget in euros between 10 and 500"
    )
    preferences: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional preferences as key-value pairs"
    )
    profile_id: Optional[str] = Field(
        default=None,
        description="ID of a predefined user profile to use",
        examples=["student_budget", "fitness_enthusiast"],
    )
    household_size: int = Field(
        default=1, ge=1, le=10, description="Number of people in household between 1 and 10"
    )
    dietary_restrictions: Optional[List[str]] = Field(
        default=None,
        description="List of dietary restrictions",
        examples=[["vegetarian", "gluten-free"]],
    )
    max_prep_time: Optional[int] = Field(
        default=None,
        ge=5,
        le=180,
        description="Maximum preparation time in minutes between 5 and 180",
    )

    @field_validator("dietary_restrictions")
    @classmethod
    def validate_dietary_restrictions(cls, v):
        if v is None:
            return v
        allowed = [
            "vegetarian",
            "vegan",
            "gluten-free",
            "dairy-free",
            "low-carb",
            "high-protein",
            "keto",
            "paleo",
        ]
        for restriction in v:
            if restriction.lower() not in allowed:
                raise ValueError(
                    f"Invalid restriction: {restriction} - " f"Allowed: {', '.join(allowed)}"
                )
        return [r.lower() for r in v]

    @field_validator("profile_id")
    @classmethod
    def validate_profile_id(cls, v):
        if v is None:
            return v
        allowed = ["common_person", "student_budget", "fitness_enthusiast", "vegetarian_single", "weight_loss"]
        if v not in allowed:
            raise ValueError(f"Invalid profile_id: {v} - " f"Allowed: {', '.join(allowed)}")
        return v


class NaturalLanguageRequest(BaseModel):
    """Request model for natural language meal plan requests"""

    message: str = Field(
        min_length=3,
        max_length=500,
        description="Natural language request describing your meal planning needs",
        examples=["I am a student on a tight budget looking for quick healthy meals"],
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, v):
        if not v.strip():
            raise ValueError("Message cannot be empty or whitespace only")
        return v.strip()


class ProfileSelectRequest(BaseModel):
    """Request model for profile-based meal plan requests"""

    profile_id: str = Field(
        description="ID of the user profile to use",
        examples=["student_budget", "fitness_enthusiast"],
    )
    additional_preferences: str = Field(
        default="",
        max_length=200,
        description="Additional preferences to apply on top of the profile",
    )

    @field_validator("profile_id")
    @classmethod
    def validate_profile_id(cls, v):
        allowed = ["common_person", "student_budget", "fitness_enthusiast", "vegetarian_single", "weight_loss"]
        if v not in allowed:
            raise ValueError(f"Invalid profile_id: {v} - " f"Allowed: {', '.join(allowed)}")
        return v


class ProfileSuggestionRequest(BaseModel):
    """Request model for getting profile suggestions"""

    message: str = Field(
        min_length=3,
        max_length=500,
        description="Natural language request to analyze for profile matching",
        examples=["I want to lose weight and eat healthy"],
    )


# Response Models


class ShoppingItem(BaseModel):
    """Model for a single shopping list item with portion-based pricing"""

    item: str = Field(description="Name of the ingredient")
    quantity: str = Field(description="Quantity needed (e.g., '3x' for 3 portions)")
    portion_grams: Optional[float] = Field(default=None, description="Grams per portion")
    total_grams: Optional[float] = Field(default=None, description="Total grams needed")
    cost_per_portion: Optional[float] = Field(default=None, description="Cost per portion in euros")
    total_price: Optional[float] = Field(
        default=None, description="Total price for this item in euros"
    )
    price_per_kg: Optional[float] = Field(default=None, description="Price per kilogram in euros")
    category: Optional[str] = Field(default=None, description="Category of the ingredient")
    estimated: Optional[bool] = Field(default=False, description="Whether the price is estimated")
    # Keep for backwards compatibility with LLM responses
    unit_price: Optional[float] = Field(
        default=None, description="Deprecated: Price per unit in euros"
    )


class UserProfile(BaseModel):
    """Model for user profile data"""

    id: str = Field(description="Unique profile identifier")
    name: str = Field(description="Display name for the profile")
    description: Optional[str] = Field(default=None, description="Description of the profile")
    calories_target: int = Field(description="Daily calorie target")
    protein_min: int = Field(description="Minimum daily protein in grams")
    budget_weekly: float = Field(description="Weekly budget in euros")
    dietary_restrictions: List[str] = Field(default=[], description="List of dietary restrictions")
    max_prep_time: Optional[int] = Field(
        default=None, description="Maximum preparation time in minutes"
    )
    household_size: int = Field(default=1, description="Number of people")
    meals_per_day: int = Field(default=3, description="Meals per day")
    goals: List[str] = Field(default=[], description="Health or diet goals")


class ProfileSuggestion(BaseModel):
    """Model for a single profile suggestion"""

    profile: UserProfile = Field(description="The suggested profile")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score 0.0-1.0")
    reason: str = Field(default="", description="Reason for this suggestion")


class ProfileSuggestionsResponse(BaseModel):
    """Response model for profile suggestions"""

    suggestions: List["ProfileSuggestion"] = Field(
        default=[], description="List of suggested profiles sorted by confidence"
    )
    default_profile: Optional[UserProfile] = Field(
        default=None, description="Default profile to use if no selection made"
    )
    requires_selection: bool = Field(
        default=False, description="Whether user should select a profile"
    )
    message: str = Field(
        default="", description="Message for the user about profile selection"
    )


class PlanSummary(BaseModel):
    """Summary statistics for a meal plan"""

    total_weekly_cost: float = Field(description="Total cost for the week in euros")
    cost_per_person: float = Field(description="Cost per person in euros")
    budget_remaining: float = Field(description="Remaining budget in euros")
    meals_planned: int = Field(description="Number of meals in the plan")


class MealPlanResponse(BaseModel):
    """Response model for meal plan generation"""

    weekly_plan: Optional[Dict[str, Any]] = Field(
        default=None, description="Weekly meal schedule organized by day and meal type"
    )
    shopping_list: Optional[List[ShoppingItem]] = Field(
        default=None, description="List of ingredients to purchase"
    )
    shopping_total: Optional[float] = Field(
        default=None, description="Total shopping cost in euros"
    )
    total_cost: Optional[str] = Field(default=None, description="Formatted total cost string")
    selected_meals: Optional[List[str]] = Field(
        default=None, description="List of selected meal names"
    )
    nutrition_analysis: Optional[Dict] = Field(
        default=None, description="Nutrition scores for each meal"
    )
    budget_analysis: Optional[Dict] = Field(default=None, description="Budget scores for each meal")
    user_profile: Optional[Dict] = Field(default=None, description="User profile used for planning")
    matched_profile: Optional[Dict] = Field(
        default=None, description="Profile matched from natural language input"
    )
    summary: Optional[PlanSummary] = Field(
        default=None, description="Summary statistics for the plan"
    )
    message: Optional[str] = Field(default=None, description="Additional message or notes")


class ProfilesResponse(BaseModel):
    """Response model for listing available profiles"""

    profiles: List[UserProfile] = Field(description="List of available user profiles")


class IngredientCost(BaseModel):
    """Model for ingredient cost information"""

    ingredient: str = Field(description="Name of the ingredient")
    price_per_gram: float = Field(description="Price per gram in euros")
    amount_grams: float = Field(description="Amount in grams")
    cost: float = Field(description="Total cost in euros")
    category: str = Field(description="Category of ingredient")
    estimated: bool = Field(default=False, description="Whether the price is estimated")


class RecipeCostResponse(BaseModel):
    """Response model for recipe cost calculation"""

    total_cost: float = Field(description="Total recipe cost in euros")
    cost_per_serving: float = Field(description="Cost per serving in euros")
    ingredient_count: int = Field(description="Number of ingredients")
    breakdown: List[IngredientCost] = Field(description="Cost breakdown by ingredient")


class HealthResponse(BaseModel):
    """Response model for health check endpoint"""

    status: str = Field(description="Health status")
    version: str = Field(description="API version")


class ErrorResponse(BaseModel):
    """Response model for error responses"""

    detail: str = Field(description="Error message")
    error_type: Optional[str] = Field(default=None, description="Type of error")
