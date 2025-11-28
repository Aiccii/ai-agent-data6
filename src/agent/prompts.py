# prompts.py - Version control your prompts!
from datetime import datetime
PROMPTS = {
    "v1.0": {
        "system": "You are a helpful assistant.",
        "created": "2024-01-15"
    },
    "v1.1": {
        "system": "You are a helpful assistant. Think step-by-step.",
        "created": "2024-02-20"
    }
}


def get_prompt(version="latest"):
    if version == "latest":
        return PROMPTS[max(PROMPTS.keys())]
    return PROMPTS.get(version)