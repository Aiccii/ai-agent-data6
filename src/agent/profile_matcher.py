"""Profile Matcher - Matches natural language requests to user profiles."""

import json
import os
from src.agent.core import llm


def load_profiles(path: str = "src/data/user_profiles.json") -> list:
    """Load user profiles from JSON file."""
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)


def get_profile_by_id(profile_id: str, path: str = "src/data/user_profiles.json") -> dict:
    """Get a specific profile by ID."""
    profiles = load_profiles(path)
    for profile in profiles:
        if profile["id"] == profile_id:
            return profile
    return None


def format_profile_summaries(profiles: list) -> str:
    """Format profiles for LLM prompt."""
    lines = []
    for p in profiles:
        restrictions = ", ".join(p["dietary_restrictions"]) if p["dietary_restrictions"] else "none"
        goals = ", ".join(p["goals"]) if p["goals"] else "general"
        lines.append(
            f"- {p['id']}: {p['description']} | "
            f"Budget: €{p['budget_weekly']}/week | "
            f"Calories: {p['calories_target']} | "
            f"Household: {p['household_size']} | "
            f"Restrictions: {restrictions} | "
            f"Goals: {goals}"
        )
    return "\n".join(lines)


def match_profile(user_input: str, profiles_path: str = "src/data/user_profiles.json") -> dict:
    """
    Match a natural language user request to the best fitting profile.

    Args:
        user_input: Natural language request from user
        profiles_path: Path to user profiles JSON

    Returns:
        Matched profile dict or None if no match
    """
    profiles = load_profiles(profiles_path)

    if not profiles:
        return None

    profile_summaries = format_profile_summaries(profiles)

    prompt = f"""You are a profile matcher for a meal planning system.

Given a user's natural language request, select the BEST matching profile ID from the available profiles.

## User Request:
"{user_input}"

## Available Profiles:
{profile_summaries}

## Instructions:
- Match based on budget mentions (student, tight budget → student_budget)
- Match based on dietary restrictions (vegetarian, vegan → vegetarian_single)
- Match based on health goals (lose weight, diet → weight_loss; gym, protein, muscle → fitness_enthusiast)
- If the request is generic or doesn't match any specific profile, return "student_budget" as default

Return ONLY the profile ID (e.g., "student_budget"), nothing else.
"""

    response = llm(prompt).strip().lower().replace('"', '').replace("'", "")

    # Clean up response - extract just the profile ID
    for profile in profiles:
        if profile["id"] in response:
            return profile

    # Default to student_budget if no match
    return get_profile_by_id("student_budget", profiles_path)


def profile_to_request(profile: dict, additional_preferences: str = "") -> dict:
    """
    Convert a user profile to a user_request dict for agents.

    Args:
        profile: User profile dict
        additional_preferences: Any extra preferences from user input

    Returns:
        user_request dict compatible with agents
    """
    goals = profile.get("goals", [])
    restrictions = profile.get("dietary_restrictions", [])

    # Build preferences string
    preferences_parts = []
    if restrictions:
        preferences_parts.extend(restrictions)
    if goals:
        preferences_parts.extend(goals)
    if additional_preferences:
        preferences_parts.append(additional_preferences)

    return {
        "profile_id": profile.get("id"),
        "profile_name": profile.get("name"),
        "calories": profile.get("calories_target", 2000),
        "protein_min": profile.get("protein_min", 50),
        "carbs_max": profile.get("carbs_max"),
        "fat_max": profile.get("fat_max"),
        "budget": profile.get("budget_weekly", 50),
        "household_size": profile.get("household_size", 1),
        "max_prep_time": profile.get("max_prep_time", 30),
        "meals_per_day": profile.get("meals_per_day", 3),
        "dietary_restrictions": restrictions,
        "allergies": profile.get("allergies", []),
        "preferences": " ".join(preferences_parts),
        "goals": goals
    }


def extract_preferences(user_input: str) -> str:
    """
    Extract additional preferences from user input that aren't profile-related.

    Args:
        user_input: Natural language request

    Returns:
        Extracted preferences string
    """
    prompt = f"""Extract any specific food preferences or requirements from this request that go beyond profile matching.

Request: "{user_input}"

Examples of things to extract:
- Specific cuisines (Italian, Asian, Mexican)
- Specific ingredients to include or avoid
- Meal type preferences (quick meals, comfort food)
- Any other specific requirements

Return ONLY the extracted preferences as a short phrase, or "none" if nothing specific.
"""

    response = llm(prompt).strip()
    if response.lower() == "none":
        return ""
    return response


def process_user_input(user_input: str, profiles_path: str = "src/data/user_profiles.json") -> dict:
    """
    Full pipeline: match profile and build user request from natural language.

    Args:
        user_input: Natural language request from user
        profiles_path: Path to user profiles JSON

    Returns:
        Complete user_request dict for agents
    """
    # Match to profile
    profile = match_profile(user_input, profiles_path)

    if not profile:
        # Return default if no profiles exist
        return {
            "profile_id": "default",
            "profile_name": "Default User",
            "calories": 2000,
            "budget": 50,
            "household_size": 1,
            "preferences": user_input,
            "dietary_restrictions": [],
            "goals": []
        }

    # Extract additional preferences
    extra_prefs = extract_preferences(user_input)

    # Build request
    return profile_to_request(profile, extra_prefs)
