import pytest
from unittest.mock import MagicMock, patch
from provider.assistant import AssistantProvider

@pytest.fixture
def mock_pinecone():
    with patch("provider.assistant.Pinecone") as mock:
        yield mock

def test_create_assistant(mock_pinecone):
    provider = AssistantProvider()
    
    # Setup mock
    mock_client = mock_pinecone.return_value
    mock_assistant = MagicMock()
    mock_assistant.name = "test-assistant"
    mock_assistant.status = "Ready"
    mock_assistant.host = "test-host"
    mock_client.assistant.create_assistant.return_value = mock_assistant

    inputs = {
        "name": "test-assistant",
        "instructions": "test instructions",
        "region": "us",
        "timeout": 30,
        "metadata": {"key": "value"}
    }

    result = provider.create(inputs)

    assert result.id == "test-assistant"
    assert result.outs["name"] == "test-assistant"
    assert result.outs["status"] == "Ready"
    mock_client.assistant.create_assistant.assert_called_once_with(
        assistant_name="test-assistant",
        instructions="test instructions",
        region="us",
        timeout=30,
        metadata={"key": "value"}
    )

def test_read_assistant(mock_pinecone):
    provider = AssistantProvider()
    
    mock_client = mock_pinecone.return_value
    mock_assistant = MagicMock()
    mock_assistant.name = "test-assistant"
    mock_assistant.status = "Ready"
    mock_assistant.host = "test-host"
    mock_assistant.metadata = {"key": "value"}
    mock_client.assistant.describe_assistant.return_value = mock_assistant

    props = {
        "instructions": "test instructions",
        "region": "us",
        "timeout": 30
    }

    result = provider.read("test-assistant", props)

    assert result.id == "test-assistant"
    assert result.outs["status"] == "Ready"
    assert result.outs["metadata"] == {"key": "value"}
    mock_client.assistant.describe_assistant.assert_called_once_with(assistant_name="test-assistant")

def test_delete_assistant(mock_pinecone):
    provider = AssistantProvider()
    mock_client = mock_pinecone.return_value

    provider.delete("test-assistant", {})

    mock_client.assistant.delete_assistant.assert_called_once_with(assistant_name="test-assistant")

def test_diff_assistant():
    provider = AssistantProvider()
    
    # No changes
    olds = {"name": "a", "region": "us", "instructions": "i"}
    news = {"name": "a", "region": "us", "instructions": "i"}
    diff = provider.diff("id", olds, news)
    assert not diff.changes
    assert not diff.replaces

    # Change name (replace)
    news_name = {"name": "b", "region": "us", "instructions": "i"}
    diff = provider.diff("id", olds, news_name)
    assert diff.changes
    assert "name" in diff.replaces

    # Change region (replace)
    news_region = {"name": "a", "region": "eu", "instructions": "i"}
    diff = provider.diff("id", olds, news_region)
    assert diff.changes
    assert "region" in diff.replaces

    # Change instructions (replace per current impl)
    news_instr = {"name": "a", "region": "us", "instructions": "new"}
    diff = provider.diff("id", olds, news_instr)
    assert diff.changes
    assert "instructions" in diff.replaces
