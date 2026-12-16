from typing import Any
from langchain_core.tools import tool
from vectorstore.chroma_setup import get_vector_store

@tool
def search_resumes(query: str, k:int=5)->list[dict[str,Any]]:
    """Search indexed resume chunks semantically for skills, experience, or job requirements."""
    vs=get_vector_store()
    results=vs.similarity_search_with_score(query)
    formatted: list[dict[str,Any]]=[]
    for doc, score in results:
        meta=doc.metadata or {}
        formatted.append({
            "resume_id":meta.get("resume_id"or "Unknown"),
            "candidate_name":meta.get("candidate_name","Unknown"),
            "chunk_index":meta.get("chunk_index",0),
            "total_chunks":meta.get("total_chunks",0),
            "score":round(float(score),4),
            "text":doc.page_content
        })
    return formatted

@tool
def get_candidate_chunks(resume_id: str) -> list[dict[str, Any]]:
    """Retrieve all indexed chunks for a specific resume_id ordered by chunk_index."""
    vs = get_vector_store()
    raw = vs.get(where={"resume_id": resume_id}, include=["documents", "metadatas"])

    ids = raw.get("ids") or []
    docs = raw.get("documents") or []
    metas = raw.get("metadatas") or []

    chunks: list[dict[str, Any]] = []
    for idx, chunk_id in enumerate(ids):
        meta = metas[idx] if idx < len(metas) and metas[idx] else {}
        chunks.append({
            "chunk_id": chunk_id,
            "resume_id": meta.get("resume_id", resume_id),
            "candidate_name": meta.get("candidate_name", "unknown"),
            "chunk_index": int(meta.get("chunk_index", idx)),
            "total_chunks": int(meta.get("total_chunks", len(ids))),
            "text": docs[idx] if idx < len(docs) else "",
        })

    chunks.sort(key=lambda c: c["chunk_index"])
    return chunks
        