from typing import Any
from langchain_text_splitters import RecursiveCharacterTextSplitter

def chunk_resume_text(
    text:str,
    resume_id: str,
    candidate_name: str,
    metadata: list[dict[str,Any]] | None=None,
    chunk_size: int=800,
    chunk_overlap: int=120
) -> list[dict[str, Any]]:
    clean_text=(text or "").strip()
    if not clean_text:
        return []
    
    splitter=RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n","\n"," ",""]
    )
    raw_chunk=splitter.split_text(clean_text)
    total=len(raw_chunk)
    base_meta=dict(metadata or {})
    
    chunks: list[dict[str,Any]]=[]
    for idx ,chunk_text in enumerate(raw_chunk):
        c_text= chunk_text.strip()
        if not c_text:
            continue
        chunk_meta={
            **base_meta,
            "resume_id":resume_id,
            "candidate_name":candidate_name,
            "chunk_idx":idx,
            "total_chunks":total,
            "char_len":len(c_text)
        }
        chunks.append({
            "chunk_id": f"{resume_id}_chunk_{idx}",
            "resume_id":resume_id,
            "candidate_name":candidate_name,
            "chunk_idx":idx,
            "total_chunks":total,
            "text":c_text,
            "metadata":chunk_meta
        })
    return chunks