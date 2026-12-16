from pathlib import Path
from pypdf import PdfReader

def extract_text_from_pdf(pdf_path: str | Path)->str:
    path=Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"File Not Found {path}")
    try:
        reader=PdfReader(str(path))
        pages_text: list[str]=[]
        for page in reader.pages:
            page_text=page.extract_text() or ""
            pages_text.append(page_text)
        return "\n".join(pages_text).strip()
    except ValueError as exc:
        raise RuntimeError(f"Failed to read PDF {path}: {exc}") from exc
    
        
        
    