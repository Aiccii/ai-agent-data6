import pytest
from unittest.mock import Mock, patch
def test_calculator_tool():
    """Test calculator tool in isolation"""
    calculator = CalculatorTool()
    result = calculator.run("2 + 2")
    assert result == 4
    result = calculator.run("10 / 2")
    assert result == 5
    with pytest.raises(ValueError):
        calculator.run("invalid expression")


@pytest.mark.asyncio
async def test_search_tool():
    """Test search tool with mocked API"""
    with patch('httpx.AsyncClient.get') as mock_get:
        mock_get.return_value.json.return_value = {
            "results": [{"title": "Test", "snippet": "..."}]
        }
    search = SearchTool()
    results = await search.run("test query")
    assert len(results) > 0
    assert "Test" in results[0]["title"]


# THIS CODE IS AN EXAMPLE, DO YOUR OWN VERSION