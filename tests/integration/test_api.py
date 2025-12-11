"""Integration tests for the API."""
import pytest
import pytest_asyncio
import httpx

# Import the app
from src.api.main import app


@pytest_asyncio.fixture
async def client():
    """Create async test client using httpx ASGITransport"""
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
class TestHealthEndpoint:
    """Tests for health check endpoint"""

    async def test_health_check(self, client):
        """Test health endpoint returns OK"""
        response = await client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["version"] == "1.0.0"


@pytest.mark.asyncio
class TestProfilesEndpoint:
    """Tests for profiles endpoint"""

    async def test_get_profiles(self, client):
        """Test getting available profiles"""
        response = await client.get("/api/profiles")
        assert response.status_code == 200
        data = response.json()
        assert "profiles" in data
        assert len(data["profiles"]) == 5

        # Check profile IDs
        profile_ids = [p["id"] for p in data["profiles"]]
        assert "student_budget" in profile_ids
        assert "fitness_enthusiast" in profile_ids


@pytest.mark.asyncio
class TestIngredientEndpoint:
    """Tests for ingredient pricing endpoint"""

    async def test_get_ingredient_price(self, client):
        """Test getting ingredient price"""
        response = await client.get("/api/ingredient/chicken")
        assert response.status_code == 200
        data = response.json()
        assert "price_per_gram" in data
        assert "cost" in data
        assert data["price_per_gram"] > 0

    async def test_get_unknown_ingredient(self, client):
        """Test getting price for unknown ingredient returns estimate"""
        response = await client.get("/api/ingredient/unknown_xyz_ingredient")
        assert response.status_code == 200
        data = response.json()
        assert data["estimated"] == True


@pytest.mark.asyncio
class TestRecipeCostEndpoint:
    """Tests for recipe cost calculation endpoint"""

    async def test_calculate_recipe_cost(self, client):
        """Test calculating recipe cost"""
        response = await client.post(
            "/api/recipe/cost",
            json=["chicken", "rice", "broccoli"]
        )
        assert response.status_code == 200
        data = response.json()
        assert "total_cost" in data
        assert "cost_per_serving" in data
        assert "breakdown" in data
        assert len(data["breakdown"]) == 3

    async def test_empty_ingredients_rejected(self, client):
        """Test that empty ingredients list is rejected"""
        response = await client.post("/api/recipe/cost", json=[])
        assert response.status_code == 400


@pytest.mark.asyncio
class TestPlanEndpoint:
    """Tests for meal planning endpoint"""

    async def test_plan_validation_rejects_invalid_calories(self, client):
        """Test plan endpoint rejects invalid calories"""
        response = await client.post("/api/plan", json={"calories": 500})
        assert response.status_code == 422  # Validation error

    async def test_plan_validation_rejects_invalid_restriction(self, client):
        """Test plan endpoint rejects invalid dietary restriction"""
        response = await client.post(
            "/api/plan",
            json={"dietary_restrictions": ["invalid_diet"]}
        )
        assert response.status_code == 422


@pytest.mark.asyncio
class TestStaticFiles:
    """Tests for static file serving"""

    async def test_root_returns_html(self, client):
        """Test root endpoint returns HTML page"""
        response = await client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers.get("content-type", "")

    async def test_metrics_endpoint(self, client):
        """Test Prometheus metrics endpoint"""
        response = await client.get("/metrics")
        assert response.status_code == 200
        content = response.text
        assert "agent_requests" in content or "python" in content
