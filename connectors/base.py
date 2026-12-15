from abc import ABC, abstractmethod
from datetime import datetime,timezone
from typing import Any , Optional
from pydantic import BaseModel, Field

class ResumeRecord(BaseModel):
    resume_id: str=Field(description="Unique ID of the resume or candidate")
    candidate_name: str=Field(description="Name of the cadidate")
    pdf_source: str | bytes=Field(description="Location fo the pdf like local path, URL/cloud link or raw bytes")
    updated_at: datetime=Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str,Any]=Field(default_factory=dict) 

class BaseResumeSource(ABC):
    @abstractmethod
    def fetch_resumes(self, since: Optional[datetime]=None)->list[ResumeRecord]:
        pass
    source_name:str
    def connect(self)->None:
        pass
    def close(self)->None:
        pass
    def __enter__(self):
        pass
    def __exit__(self, exc_type, exc, tb):
        pass