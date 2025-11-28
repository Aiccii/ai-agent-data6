@pytest.mark.e2e
@pytest.mark.asyncio
async def test_real_agent_execution():
    """Test with real LLM (expensive, run less frequently)"""
    agent = Agent(
        llm=OpenAI(model="gpt-4", temperature=0),
        tools=[CalculatorTool(), SearchTool()]
    )
    # Test case from golden dataset
    result = await agent.run(
        "What is 25% of 80, and what is that number times 3?"
    )
    # Check for correct answer
    assert "60" in result or "sixty" in result.lower()
    # Check agent used calculator
    assert any(step.tool == "calculator" for step in agent.execution_trace)


# THE ABOVE CODE IS AN EXAMPLE DO SOMETHING SIMILAR