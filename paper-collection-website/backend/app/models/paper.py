from sqlalchemy import Column, Integer, String, Text, Date, DateTime, JSON
from sqlalchemy.sql import func
from app.db import Base


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    arxiv_id = Column(String(50), unique=True, nullable=False, index=True)
    title = Column(String(1000), nullable=False)
    authors = Column(Text, nullable=False)  # JSON array of author names
    abstract = Column(Text, nullable=False)
    published_date = Column(Date, nullable=False, index=True)
    collected_at = Column(DateTime(timezone=True), server_default=func.now())
    pdf_url = Column(String(500))
    arxiv_url = Column(String(500))
    categories = Column(Text, nullable=False)  # JSON array of categories
    keywords = Column(Text)  # JSON array of extracted keywords

    def to_dict(self):
        return {
            "id": self.id,
            "arxiv_id": self.arxiv_id,
            "title": self.title,
            "authors": self.authors,
            "abstract": self.abstract,
            "published_date": self.published_date.isoformat() if self.published_date else None,
            "collected_at": self.collected_at.isoformat() if self.collected_at else None,
            "pdf_url": self.pdf_url,
            "arxiv_url": self.arxiv_url,
            "categories": self.categories,
            "keywords": self.keywords,
        }
