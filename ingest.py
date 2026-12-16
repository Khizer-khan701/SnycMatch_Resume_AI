from connectors.local_folder import LocalFolderConnector
from extractors.extractors import extract_text_from_pdf
from pathlib import Path
from typing import Optional
from datetime import datetime

def run_ingestion(folder_path: str | Path, since:Optional[datetime]=None, min_chars: int=150, max_chars:int=40_000):
    connector=LocalFolderConnector(folder_path)
    records= connector.fetch_resumes(since=since)
    extracted_items: list[dict]=[]
    for record in records:
        try:
            text=extract_text_from_pdf(record.pdf_source)
        except RuntimeError as exc:
            print(f'[WARN] Extraction Failed for {record.resume_id}: {exc}')
            continue
        clean_text=text.strip()
        if not clean_text:
            print(f"[SKIP] Empty text for '{record.resume_id}'")
            continue
        if len(clean_text) < min_chars:
            print(
                f"[SKIP] Too short ({len(clean_text)} chars < {min_chars}) for '{record.resume_id}'"
            )
            continue
        
        extracted_items.append({
            "resume_id":record.resume_id,
            "candidate_name":record.candidate_name,
            "text":clean_text,
            "metadata":record.metadata
        })
    return extracted_items
    