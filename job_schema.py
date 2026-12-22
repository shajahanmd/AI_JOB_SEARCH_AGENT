
from pydantic import BaseModel
from typing import Optional


class Job(BaseModel):

    title: str

    company: str

    location: str

    description: Optional[str] = None

    url: str

    source: Optional[str] = None
