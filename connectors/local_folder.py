from pathlib import Path
from .base import BaseResumeSource, ResumeRecord
from datetime import datetime,timezone
from typing import Optional

class LocalFolderConnector(BaseResumeSource):
    source_name="local_folder"
    def __init__(self,folder_path):
        self.folder_path=Path(folder_path)
        if not self.folder_path.exists():
            raise FileNotFoundError("Directory Not found")
        if not self.folder_path.is_dir():
            raise NotADirectoryError("This is not directory")
    
    def fetch_resumes(self, since:Optional[datetime] = None)->list[ResumeRecord]:
        records: list[ResumeRecord]=[]
        for file in self.folder_path.iterdir():
            if file.is_file() and file.suffix.lower()==".pdf":
                updated_at=datetime.fromtimestamp(file.stat().st_mtime,tz=timezone.utc)
                if since is not None and updated_at<=since:
                    continue
                record=ResumeRecord(
                    resume_id=file.stem,
                    candidate_name=file.stem.replace("_"," ").replace("-"," ").title(),
                    pdf_source=str(file),
                    updated_at=updated_at,
                    metadata={"file_name":file.name, "size_bytes":file.stat().st_size,"source":self.source_name}
                )
                records.append(record)
        print(records)
        return records
        