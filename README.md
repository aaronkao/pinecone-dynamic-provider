# Pinecone Assistant Pulumi Dynamic Provider

This project implements a Pulumi Dynamic Provider for Pinecone Assistant.

## Prerequisites

- Python 3.8+
- Pulumi CLI
- Pinecone API Key

## Installation

1. Initialize the project (if not already done):
   ```bash
   uv sync
   ```

2. Set your Pinecone API Key:
   ```bash
   export PINECONE_API_KEY="your-api-key"
   ```

## Usage

The provider exposes two resources:
- `Assistant`: Manages a Pinecone Assistant.
- `AssistantFile`: Manages files uploaded to an Assistant.

See `__main__.py` for an example usage.

## Running

```bash
pulumi up
```

## Resources

### Assistant

```python
from provider import Assistant

assistant = Assistant("my-assistant",
    assistant_name="my-assistant-name",
    instructions="Instructions for the assistant",
    region="us", # Optional, default: us
    timeout=30, # Optional
    metadata={"key": "value"} # Optional
)
```

### AssistantFile

```python
from provider import AssistantFile

file = AssistantFile("my-file",
    assistant_name=assistant.name,
    file_path="/path/to/file.txt",
    metadata={"key": "value"}, # Optional
    content_hash="md5-hash-of-file" # Optional, triggers update if changed
)
```
