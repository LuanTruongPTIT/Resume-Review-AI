from pydantic import BaseModel, Field
from typing import Literal


class PagingSchema(BaseModel):
    """Schema for pagination information matching frontend IPaging interface"""
    page: int = Field(default=1, ge=1, description="Current page number")
    limit: int = Field(default=10, ge=1, le=100, description="Number of items per page")
    sort: str = Field(default="id", description="Field to sort by")
    order: Literal["asc", "desc"] = Field(default="asc", description="Sort order")

    class Config:
        json_schema_extra = {
            "example": {
                "page": 1,
                "limit": 10,
                "sort": "id",
                "order": "asc"
            }
        }
