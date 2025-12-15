import pulumi
from provider import Assistant, AssistantFile
import os

import hashlib

def get_file_hash(filepath):
    with open(filepath, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()

# Create a dummy file for testing
test_file_path = os.path.abspath("test_doc.txt")
if not os.path.exists(test_file_path):
    with open(test_file_path, "w") as f:
        f.write("This is a test document for Pinecone Assistant.")

assistant = Assistant("my-assistant",
    assistant_name="test-assistant-pulumi",
    instructions="You are a helpful assistant.",
    region="us" # Adjust if needed
)

file = AssistantFile("my-file",
    assistant_name=assistant.name,
    file_path=test_file_path,
    content_hash=get_file_hash(test_file_path)
)

pulumi.export("assistant_name", assistant.name)
pulumi.export("file_id", file.id)
pulumi.export("file_status", file.status)
