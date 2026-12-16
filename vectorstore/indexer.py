from vectorstore.chroma_setup import get_vector_store
from typing import Any
from chunkers.text_chunker import chunk_resume_text
from ingest import run_ingestion
from langchain_core.documents import Document
import time
from google.genai.errors import ClientError

def _flat_metadata(meta: dict[str,Any]| None)->dict[str, str | int | float | bool]:
    clean: dict[str, str | int | float | bool]={}
    for key, val in (meta or {}).items():
        if val is None:
            continue
        if isinstance(val,(str,int,float,bool)):
            clean[key]=val
        else:
            clean[key]=str(val)
    return clean
    

def index_folder(
    folder_path: str,
    chunk_size: int=800,
    chunk_overlap: int=120,
    batch_size: int=10,
)->dict[str,int]:
    ingested=run_ingestion(folder_path)
    vs=get_vector_store()
    all_docs: list[Document]=[]
    all_ids: list[str]=[]
    
    for item in ingested:
        chunks=chunk_resume_text(
            text=item["text"],
            resume_id=item["resume_id"],
            candidate_name=item["candidate_name"],
            metadata=item.get("metadata"),
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )
        for ch in chunks:
            doc=Document(
                page_content=ch["text"],
                metadata=_flat_metadata(ch.get("metadata"))
            )
            all_docs.append(doc)
            all_ids.append(ch["chunk_id"])
    for i in range(0,len(all_docs),batch_size):
        docs_batch=all_docs[i:i+batch_size]
        ids_batch=all_ids[i:i+batch_size]
        while True:
            try:
                vs.add_documents(documents=docs_batch,ids=ids_batch)
                break
            except Exception as exc:
                if "429" in str(exc) or "RESOURCE_EXHASUTED" in str(exc):
                    time.sleep(25)
                else:
                    raise
        time.sleep(1.5)
    return {
        "resumes_ingested":len(ingested),
        "chunks_indexed":len(all_docs)
    }