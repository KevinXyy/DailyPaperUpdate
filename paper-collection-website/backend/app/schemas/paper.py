from pydantic import BaseModel
from datetime import date, datetime
from typing import List, Optional


class PaperBase(BaseModel):
    arxiv_id: str
    title: str
    authors: str  # JSON string
    abstract: str
    published_date: date
    pdf_url: Optional[str] = None
    arxiv_url: Optional[str] = None
    categories: str  # JSON string
    keywords: Optional[str] = None


class PaperCreate(PaperBase):
    pass


class Paper(PaperBase):
    id: int
    collected_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaperListResponse(BaseModel):
    papers: List[Paper]
    total: int
    has_more: bool


class PaperDetail(Paper):
    pass
