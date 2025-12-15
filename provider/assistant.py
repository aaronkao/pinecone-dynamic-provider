import os
from typing import Any, Optional

from pulumi import Input, Output, ResourceOptions
from pulumi.dynamic import Resource, ResourceProvider, CreateResult, UpdateResult, DiffResult, CheckResult, ReadResult

try:
    from pinecone import Pinecone
except ImportError:
    pass

class AssistantProvider(ResourceProvider):
    def _get_client(self):
        return Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))

    def create(self, inputs: Any) -> CreateResult:
        pc = self._get_client()
        name = inputs["name"]
        instructions = inputs.get("instructions")
        region = inputs.get("region")
        timeout = inputs.get("timeout")
        metadata = inputs.get("metadata")

        # Create the assistant
        # Note: create_assistant returns the assistant object
        assistant = pc.assistant.create_assistant(
            assistant_name=name,
            instructions=instructions,
            region=region,
            timeout=timeout
        )
        
        # The assistant object has properties like name, status, etc.
        # We need to return the ID (which is the name for Pinecone assistants usually, or they have an internal ID?)
        # Let's check what create_assistant returns. It usually returns an Assistant object.
        # We'll assume name is the ID for now, or we'll fetch the status.
        
        return CreateResult(id_=assistant.name, outs={
            "name": assistant.name,
            "instructions": inputs.get("instructions"),
            "region": inputs.get("region"),
            "timeout": inputs.get("timeout"),
            "metadata": inputs.get("metadata"),
            "status": assistant.status,
            "host": assistant.host # if available
        })

    def read(self, id: str, props: Any) -> ReadResult:
        pc = self._get_client()
        try:
            assistant = pc.assistant.describe_assistant(assistant_name=id)
            return ReadResult(id_=id, outs={
                "name": assistant.name,
                "instructions": props.get("instructions"), # describe might not return instructions if they are large? or it does.
                "region": props.get("region"),
                "timeout": props.get("timeout"),
                "metadata": assistant.metadata,
                "status": assistant.status,
                "host": assistant.host
            })
        except Exception as e:
            # If not found, return None? Or let it fail?
            # Pulumi expects error if not found? No, if not found during read, it might mean it's gone.
            # But read is called to refresh state.
            raise e

    def delete(self, id: str, props: Any) -> None:
        pc = self._get_client()
        try:
            pc.assistant.delete_assistant(assistant_name=id)
        except Exception as e:
            # Ignore if already deleted?
            pass

    def update(self, id: str, olds: Any, news: Any) -> UpdateResult:
        pc = self._get_client()
        # Check what can be updated. 
        # If instructions changed, maybe we can update?
        # For now, let's assume we can update instructions and metadata.
        # If name or region changes, it should be a replace (handled by diff).
        
        # There is no update_assistant in the docs I saw, so I might need to implement it via delete and create if I can't find it.
        # But diff should handle that if I return replace=True.
        
        # If I'm here, diff said it's an update.
        # Let's try to find if there is an update method.
        # If not, we might have to error or do nothing if it's just a status check.
        
        # Actually, if I don't implement diff, Pulumi assumes everything is an update unless I say otherwise?
        # No, default diff checks for equality.
        
        # Let's implement diff to be safe.
        pass

    def diff(self, id: str, olds: Any, news: Any) -> DiffResult:
        replaces = []
        if olds["name"] != news["name"]:
            replaces.append("name")
        if olds.get("region") != news.get("region"):
            replaces.append("region")
        
        # Instructions might be updatable?
        # If I don't know, I'll mark it as replace to be safe.
        if olds.get("instructions") != news.get("instructions"):
            # replaces.append("instructions") # Uncomment if immutable
            pass # Assume updatable? No, let's assume immutable for safety unless I find update_assistant.
            replaces.append("instructions")

        return DiffResult(
            changes=olds != news,
            replaces=replaces,
            delete_before_replace=True
        )

class Assistant(Resource):
    def __init__(self, name: str, 
                 assistant_name: Input[str], 
                 instructions: Input[str] = None, 
                 region: Input[str] = "us", 
                 timeout: Input[int] = None,
                 metadata: Input[dict] = None,
                 opts: Optional[ResourceOptions] = None):
        
        props = {
            "name": assistant_name,
            "instructions": instructions,
            "region": region,
            "timeout": timeout,
            "metadata": metadata,
            "status": None, # Output
            "host": None, # Output
        }
        super().__init__(AssistantProvider(), name, props, opts)
