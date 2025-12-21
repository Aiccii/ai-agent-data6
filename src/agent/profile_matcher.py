"""Profile Matcher - Matches natural language requests to user profiles."""

import json
import os
from src.agent.core import llm

# Default profile ID when no specific match or user declines suggestions
DEFAULT_PROFILE_ID = "common_person"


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


def get_default_profile(path: str = "src/data/user_profiles.json") -> dict:
    """Get the default common_person profile."""
    return get_profile_by_id(DEFAULT_PROFILE_ID, path)


def format_profile_summaries(profiles: list) -> str:
    """Format profiles for LLM prompt."""
    lines = []
    for p in profiles:
        restrictions = ", ".join(p["dietary_restrictions"]) if p["dietary_restrictions"] else "none"
        goals = ", ".join(p["goals"]) if p["goals"] else "general"
        lines.append(
            f"- {p['id']}: {p['description']} | "
            f"Budget: EUR{p['budget_weekly']}/week | "
            f"Calories: {p['calories_target']} | "
            f"Household: {p['household_size']} | "
            f"Restrictions: {restrictions} | "
            f"Goals: {goals}"
        )
    return "\n".join(lines)


def suggest_profiles(user_input: str, profiles_path: str = "src/data/user_profiles.json") -> dict:
    """
    Suggest matching profiles for a natural language request WITHOUT auto-selecting.

    Args:
        user_input: Natural language request from user
        profiles_path: Path to user profiles JSON

    Returns:
        Dict with:
        - suggestions: List of suggested profiles with confidence
        - default_profile: The common_person profile to use if no selection
        - requires_selection: True if user should choose a profile
    """
    profiles = load_profiles(profiles_path)

    if not profiles:
        return {
            "suggestions": [],
            "default_profile": None,
            "requires_selection": False
        }

    # Exclude common_person from suggestions (it's the fallback)
    specialized_profiles = [p for p in profiles if p["id"] != DEFAULT_PROFILE_ID]

    profile_summaries = format_profile_summaries(specialized_profiles)

    prompt = f"""You are a profile matcher for a meal planning system.

Given a user's natural language request, analyze which profiles might be relevant.

## User Request:
"{user_input}"

## Available Specialized Profiles:
{profile_summaries}

## Instructions:
- Analyze the request for keywords related to each profile
- Return a JSON object with profile IDs and confidence scores (0.0 to 1.0)
- Only include profiles with confidence > 0.3
- If the request is very generic, return empty matches

Return ONLY valid JSON in this format:
{{"matches": [{{"profile_id": "...", "confidence": 0.8, "reason": "..."}}]}}
"""

    try:
        response = llm(prompt).strip()
        # Parse JSON from response
        if "```json" in response:
            response = response.split("```json")[1].split("```")[0]
        elif "```" in response:
            response = response.split("```")[1].split("```")[0]

        result = json.loads(response)
        matches = result.get("matches", [])

        # Build suggestions list with full profile data
        suggestions = []
        for match in matches:
            profile = get_profile_by_id(match["profile_id"], profiles_path)
            if profile:
                suggestions.append({
                    "profile": profile,
                    "confidence": match.get("confidence", 0.5),
                    "reason": match.get("reason", "")
                })

        # Sort by confidence
        suggestions.sort(key=lambda x: x["confidence"], reverse=True)

        return {
            "suggestions": suggestions,
            "default_profile": get_default_profile(profiles_path),
            "requires_selection": len(suggestions) > 0
        }

    except (json.JSONDecodeError, KeyError):
        # If LLM fails, return empty suggestions with default
        return {
            "suggestions": [],
            "default_profile": get_default_profile(profiles_path),
            "requires_selection": False
        }


def match_profile(user_input: str, profiles_path: str = "src/data/user_profiles.json") -> dict:
    """
    Match a natural language user request to the best fitting profile.

    This function auto-selects when there's a clear match, otherwise returns default.
    Use suggest_profiles() if you want to give the user a choice.

    Args:
        user_input: Natural language request from user
        profiles_path: Path to user profiles JSON

    Returns:
        Matched profile dict or default profile if no clear match
    """
    profiles = load_profiles(profiles_path)

    if not profiles:
        return None

    # Exclude common_person from matching (it's the fallback)
    specialized_profiles = [p for p in profiles if p["id"] != DEFAULT_PROFILE_ID]
    profile_summaries = format_profile_summaries(specialized_profiles)

    prompt = f"""You are a profile matcher for a meal planning system.

Given a user's natural language request, select the BEST matching profile ID from the available profiles.

## User Request:
"{user_input}"

## Available Profiles:
{profile_summaries}

## Instructions:
- Match based on budget mentions (student, tight budget -> student_budget)
- Match based on dietary restrictions (vegetarian, vegan -> vegetarian_single)
- Match based on health goals (lose weight, diet -> weight_loss; gym, protein, muscle -> fitness_enthusiast)
- IMPORTANT: If the request is generic or doesn't clearly match any specific profile, return "none"
- Only return a profile ID if you are confident it matches

Return ONLY the profile ID (e.g., "student_budget") or "none" if no clear match.
"""

    response = llm(prompt).strip().lower().replace('"', "").replace("'", "")

    # Check for explicit "none" or no match
    if "none" in response:
        return get_default_profile(profiles_path)

    # Clean up response - extract just the profile ID
    for profile in specialized_profiles:
        if profile["id"] in response:
            return profile

    # Default to common_person if no match
    return get_default_profile(profiles_path)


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
        "budget": profile.get("budget_weekly", 80),
        "household_size": profile.get("household_size", 1),
        "max_prep_time": profile.get("max_prep_time", 30),
        "meals_per_day": profile.get("meals_per_day", 3),
        "dietary_restrictions": restrictions,
        "allergies": profile.get("allergies", []),
        "preferences": " ".join(preferences_parts),
        "goals": goals,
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


def process_user_input(
    user_input: str,
    profile_id: str = None,
    profiles_path: str = "src/data/user_profiles.json"
) -> dict:
    """
    Full pipeline: match profile and build user request from natural language.

    Args:
        user_input: Natural language request from user
        profile_id: Optional explicit profile ID (if user already selected)
        profiles_path: Path to user profiles JSON

    Returns:
        Complete user_request dict for agents
    """
    # If profile_id is explicitly provided, use it
    if profile_id:
        profile = get_profile_by_id(profile_id, profiles_path)
        if profile:
            extra_prefs = extract_preferences(user_input)
            return profile_to_request(profile, extra_prefs)

    # Otherwise, match to profile
    profile = match_profile(user_input, profiles_path)

    if not profile:
        # Return default if no profiles exist
        return {
            "profile_id": DEFAULT_PROFILE_ID,
            "profile_name": "Common Person",
            "calories": 2000,
            "budget": 80,
            "household_size": 1,
            "preferences": user_input,
            "dietary_restrictions": [],
            "goals": ["balanced", "healthy"],
        }

    # Extract additional preferences
    extra_prefs = extract_preferences(user_input)

    # Build request
    return profile_to_request(profile, extra_prefs)
