from abc import ABC, abstractmethod
import os
from google import genai
from .prompts import get_prompt


# Initialize the GenAI client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# LLM utility
def llm(prompt: str) -> str:
    model = client.get_model("gemini-1.5-flash")
    response = model.generate_content(prompt)
    return response.text

# Base agent
class BaseAgent(ABC):
    def __init__(self, name, version="latest", tools=None):
        self.name = name
        prompt_pack = get_prompt(version)
        self.system_prompt = prompt_pack["system"].get(name, "")
        self.tools = tools or {}

    @abstractmethod
    def run(self, user_request, meals):
        pass