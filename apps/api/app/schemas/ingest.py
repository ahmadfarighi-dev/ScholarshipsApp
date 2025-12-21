from datetime import date

from pydantic import BaseModel, Field


class DiscoveredScholarshipIn(BaseModel):
    name: str = Field(min_length=3, max_length=500)
    source_url: str = Field(min_length=5, max_length=5000)


class IngestResult(BaseModel):
    created: int
    updated: int
    merged_fuzzy: int
    last_verified: date
