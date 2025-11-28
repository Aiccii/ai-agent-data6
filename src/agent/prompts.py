# prompts.py - Version control your prompts!
from datetime import datetime

PROMPTS = {
    "v1.0": {
        "system": {
            "nutritionist": "You are a Nutritionist Agent. Ensure macros balance.",
            "budget": "You are a Budget Agent. Minimize costs and maximize reuse.",
            "curator": "You are a Recipe Curator Agent. Pick meals matching preferences.",
            "scheduler": "You are a Scheduler Agent. Build weekly meal plan + shopping list."
        },
        "created": "2025-01-01"
    },
    "v1.1": {
        "system": {
            "nutritionist": "You are a Nutritionist Agent. Think step-by-step about calories and macros.",
            "budget": "You are a Budget Agent. Think step-by-step about cost optimization.",
            "curator": "You are a Recipe Curator Agent. Think step-by-step for best meal selection.",
            "scheduler": "You are a Scheduler Agent. Think step-by-step to plan weekly meals."
        },
        "created": "2025-02-20"
    }
}

def get_prompt(version="latest"):
    if version == "latest":
        return PROMPTS[max(PROMPTS.keys())]
    return PROMPTS.get(version, PROMPTS["v1.0"]) # fallback
