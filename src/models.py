from typing import List, Optional

from pydantic import BaseModel


class QueryRequest(BaseModel):
    # Request body for the /query endpoint
    query: str
    top_k: Optional[int] = None


class QueryResponse(BaseModel):
    # Response body for the /query endpoint
    answer: str
    contexts: List[str]
