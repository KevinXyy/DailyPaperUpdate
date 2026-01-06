from pydantic import BaseModel
from datetime import date


class AvailableDate(BaseModel):
    date: date
    paper_count: int


class DateRange(BaseModel):
    earliest_date: date
    latest_date: date
