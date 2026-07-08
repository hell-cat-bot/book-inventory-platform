from pydantic import BaseModel

import uuid
from datetime import datetime
from typing import List


class TagModel(BaseModel):
    uid: uuid.UUID
    name: str
    created_at: datetime


class CreateTagModel(BaseModel):
    name: str


class TagAddModel(BaseModel):
    tags: List[CreateTagModel]

class TagListModel(BaseModel):
    tags: List[TagModel]