@pytest.mark.asyncio
async def test_agent_search_and_summarize():
    """Test agent can search and summarize"""
    # Mock LLM to return predictable responses
    mock_llm = Mock()
    mock_llm.call.side_effect = [
        # First call: decide to use search tool
        LLMResponse(content=None,tool_calls=[ToolCall(name="search", arguments={"query": "Python"})]),
        # Second call: summarize results
        LLMResponse(content="Python is a programming language...",
                    tool_calls=[])
    ]
    agent = Agent(llm=mock_llm, tools=[SearchTool()])
    result = await agent.run("Tell me about Python")
    assert "programming language" in result.lower()
    assert mock_llm.call.call_count == 2

# ABOVE IS AN EXAMPLE, MAKE SOMETHING BASED ON OUR CODE