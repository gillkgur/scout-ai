from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, HttpUrl


class JobCreate(BaseModel):
    source_url: HttpUrl
    title: str | None = None
    company: str | None = None
    location: str | None = None
    description: str | None = None
    salary: str | None = None


class Job(JobCreate):
    id: UUID
    status: str = "unreviewed"
    created_at: datetime
    updated_at: datetime
