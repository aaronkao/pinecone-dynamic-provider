import pytest
from unittest.mock import MagicMock, patch
from provider.file import AssistantFileProvider

@pytest.fixture
def mock_pinecone():
    with patch("provider.file.Pinecone") as mock:
        yield mock

def test_create_file(mock_pinecone):
    provider = AssistantFileProvider()
    
    mock_client = mock_pinecone.return_value
    mock_assistant = MagicMock()
    mock_client.assistant.Assistant.return_value = mock_assistant
    
    mock_file = MagicMock()
    mock_file.id = "file-id"
    mock_file.name = "test.txt"
    mock_file.status = "Available"
    mock_file.percent_done = 1.0
    mock_file.signed_url = "http://url"
    mock_assistant.upload_file.return_value = mock_file

    inputs = {
        "assistant_name": "test-assistant",
        "file_path": "/path/to/test.txt",
        "metadata": {"key": "value"}
    }

    result = provider.create(inputs)

    assert result.id == "file-id"
    assert result.outs["status"] == "Available"
    mock_assistant.upload_file.assert_called_once_with(
        file_path="/path/to/test.txt",
        metadata={"key": "value"}
    )

def test_delete_file(mock_pinecone):
    provider = AssistantFileProvider()
    mock_client = mock_pinecone.return_value
    mock_assistant = MagicMock()
    mock_client.assistant.Assistant.return_value = mock_assistant

    provider.delete("file-id", {"assistant_name": "test-assistant"})

    mock_client.assistant.Assistant.assert_called_with(assistant_name="test-assistant")
    mock_assistant.delete_file.assert_called_once_with(file_id="file-id")

def test_read_file(mock_pinecone):
    provider = AssistantFileProvider()
    
    mock_client = mock_pinecone.return_value
    mock_assistant = MagicMock()
    mock_client.assistant.Assistant.return_value = mock_assistant
    
    mock_file = MagicMock()
    mock_file.id = "file-id"
    mock_file.name = "test.txt"
    mock_file.status = "Available"
    mock_file.percent_done = 1.0
    mock_file.signed_url = "http://url"
    mock_file.metadata = {"key": "value"}
    
    mock_assistant.list_files.return_value = [mock_file]

    props = {
        "assistant_name": "test-assistant",
        "file_path": "/path/to/test.txt"
    }

    result = provider.read("file-id", props)

    assert result.id == "file-id"
    assert result.outs["status"] == "Available"
    
    # Test not found
    mock_assistant.list_files.return_value = []
    result = provider.read("file-id", props)
    assert result is None

def test_diff_file():
    provider = AssistantFileProvider()
    
    olds = {"assistant_name": "a", "file_path": "p", "content_hash": "h"}
    news = {"assistant_name": "a", "file_path": "p", "content_hash": "h"}
    
    # No changes
    diff = provider.diff("id", olds, news)
    assert not diff.changes

    # Change file path (replace)
    news_path = {"assistant_name": "a", "file_path": "p2", "content_hash": "h"}
    diff = provider.diff("id", olds, news_path)
    assert diff.changes
    assert "file_path" in diff.replaces

    # Change content hash (replace)
    news_hash = {"assistant_name": "a", "file_path": "p", "content_hash": "h2"}
    diff = provider.diff("id", olds, news_hash)
    assert diff.changes
    assert "content_hash" in diff.replaces
