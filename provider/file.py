import os
from typing import Any, Optional

from pulumi import Input, Output, ResourceOptions, FileAsset
from pulumi.dynamic import Resource, ResourceProvider, CreateResult, UpdateResult, DiffResult, CheckResult, ReadResult

try:
    from pinecone import Pinecone
except ImportError:
    pass

class AssistantFileProvider(ResourceProvider):
    def _get_client(self):
        return Pinecone(api_key=os.environ.get("PINECONE_API_KEY"))

    def create(self, inputs: Any) -> CreateResult:
        pc = self._get_client()
        assistant_name = inputs["assistant_name"]
        file_path = inputs["file_path"]
        metadata = inputs.get("metadata")

        assistant = pc.assistant.Assistant(assistant_name=assistant_name)
        
        # Upload file
        # upload_file returns a File object
        resp = assistant.upload_file(
            file_path=file_path,
            metadata=metadata
        )
        
        return CreateResult(id_=resp.id, outs={
            "id": resp.id,
            "name": resp.name, # The filename
            "assistant_name": assistant_name,
            "file_path": file_path,
            "metadata": metadata,
            "status": resp.status,
            "percent_done": resp.percent_done,
            "signed_url": resp.signed_url
        })

    def delete(self, id: str, props: Any) -> None:
        pc = self._get_client()
        assistant_name = props["assistant_name"]
        try:
            assistant = pc.assistant.Assistant(assistant_name=assistant_name)
            assistant.delete_file(file_id=id)
        except Exception:
            pass

    def read(self, id: str, props: Any) -> ReadResult:
        pc = self._get_client()
        assistant_name = props["assistant_name"]
        try:
            assistant = pc.assistant.Assistant(assistant_name=assistant_name)
            # list_files and find by id? There is no get_file(id) apparently?
            # The docs showed list_files.
            files = assistant.list_files()
            found = next((f for f in files if f.id == id), None)
            
            if found:
                return ReadResult(id_=id, outs={
                    "id": found.id,
                    "name": found.name,
                    "assistant_name": assistant_name,
                    "file_path": props["file_path"], # Keep the path
                    "metadata": found.metadata,
                    "status": found.status,
                    "percent_done": found.percent_done,
                    "signed_url": found.signed_url
                })
            else:
                # Not found
                return None
        except Exception:
            return None

    def diff(self, id: str, olds: Any, news: Any) -> DiffResult:
        replaces = []
        if olds["assistant_name"] != news["assistant_name"]:
            replaces.append("assistant_name")
        if olds["file_path"] != news["file_path"]:
            replaces.append("file_path")
        
        # If content_hash changes, we should replace (re-upload)
        if olds.get("content_hash") != news.get("content_hash"):
            replaces.append("content_hash")
        
        # If metadata changes, can we update? 
        # Probably not for files, usually need to re-upload.
        if olds.get("metadata") != news.get("metadata"):
            replaces.append("metadata")

        return DiffResult(
            changes=olds != news,
            replaces=replaces,
            delete_before_replace=True
        )

class AssistantFile(Resource):
    def __init__(self, name: str, 
                 assistant_name: Input[str], 
                 file_path: Input[str], 
                 metadata: Input[dict] = None,
                 content_hash: Input[str] = None,
                 opts: Optional[ResourceOptions] = None):
        
        props = {
            "assistant_name": assistant_name,
            "file_path": file_path,
            "metadata": metadata,
            "content_hash": content_hash,
            "id": None, # Output
            "name": None, # Output (filename)
            "status": None, # Output
            "percent_done": None, # Output
            "signed_url": None, # Output
        }
        super().__init__(AssistantFileProvider(), name, props, opts)
