from abc import ABC, abstractmethod
import os
import json
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()
from src.agent.prompts import get_prompt, get_rag_prompt
from src.monitoring.logging import AgentLogger

# Initialize logger
logger = AgentLogger("core")

# Initialize the GenAI client
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def llm(prompt: str) -> str:
    """Call Gemini LLM and return response text"""
    start_time = time.time()

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        duration_ms = (time.time() - start_time) * 1000
        logger.info(
            "llm_call_success",
            model="gemini-2.5-flash",
            prompt_length=len(prompt),
            response_length=len(response.text),
            duration_ms=round(duration_ms, 2)
        )
        return response.text
    except Exception as e:
        duration_ms = (time.time() - start_time) * 1000
        logger.error(
            "llm_call_failed",
            model="gemini-2.5-flash",
            error_type=type(e).__name__,
            error_message=str(e),
            duration_ms=round(duration_ms, 2)
        )
        raise


def llm_json(prompt: str) -> dict:
    """Call LLM and parse JSON response"""
    response = llm(prompt)

    # Clean response by removing markdown code blocks if present
    cleaned = response.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    try:
        result = json.loads(cleaned.strip())
        logger.debug("json_parse_success", keys=list(result.keys()) if result else [])
        return result
    except json.JSONDecodeError as e:
        logger.warning("json_parse_failed", error=str(e), response_preview=cleaned[:100])
        return {}


class BaseAgent(ABC):
    def __init__(self, name, version="latest", tools=None, rag=None):
        self.name = name
        prompt_pack = get_prompt(version)
        self.system_prompt = prompt_pack["system"].get(name, "")
        self.rag_prompt_template = get_rag_prompt(name)
        self.tools = tools or {}
        self.rag = rag  # RAG instance for recipe retrieval

    @abstractmethod
    def run(self, user_request, meals=None, **kwargs):
        pass

    def format_recipes(self, recipes: list) -> str:
        """Format recipes for prompt injection"""
        lines = []
        for r in recipes:
            lines.append(f"- {r['name']}: {r['calories']} cal, {r['protein']}g protein, €{r['cost']}")
        return "\n".join(lines)
