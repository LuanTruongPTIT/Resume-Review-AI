from typing import TypeVar, Generic, Dict, Any, Optional
from pydantic import BaseModel, Field
from .paging import PagingSchema


T = TypeVar('T')


class ApiResponse(BaseModel, Generic[T]):
    """
    Generic API response schema matching frontend IApiResponse<T> interface.
    
    This class provides a standardized response format for all API endpoints,
    ensuring consistency between backend and frontend.
    
    Example usage:
        # For a list endpoint
        response = ApiResponse.success(
            data=users,
            paging={"page": 1, "limit": 10, "sort": "id", "order": "asc"},
            total=100,
            filter={"role": "admin"}
        )
        
        # For a single item endpoint
        response = ApiResponse.success(
            data=user,
            paging={"page": 1, "limit": 1, "sort": "id", "order": "asc"},
            total=1
        )
    """
    data: T = Field(..., description="Response data of generic type T")
    message: Optional[str] = Field(default=None, description="Response message")
    paging: Optional[PagingSchema] = Field(default=None, description="Pagination information")
    total: Optional[int] = Field(default=None, description="Total number of items")
    filter: Optional[Dict[str, Any]] = Field(default=None, description="Applied filters")

    class Config:
        # Exclude fields with None values from JSON response
        exclude_none = True
        json_schema_extra = {
            "example": {
                "data": [],
                "paging": {
                    "page": 1,
                    "limit": 10,
                    "sort": "id",
                    "order": "asc"
                },
                "total": 0,
                "filter": {}
            }
        }

    @classmethod
    def success(
        cls,
        data: T,
        paging: Dict[str, Any] | PagingSchema | None = None,
        total: int = 0,
        filter: Dict[str, Any] | None = None
    ) -> "ApiResponse[T]":
        """
        Create a successful API response.
        
        Args:
            data: The response data
            paging: Pagination information (dict or PagingSchema)
            total: Total number of items
            filter: Applied filters
            
        Returns:
            ApiResponse instance
        """
        if paging is None:
            paging = PagingSchema()
        elif isinstance(paging, dict):
            paging = PagingSchema(**paging)
            
        if filter is None:
            filter = {}
            
        return cls(
            data=data,
            paging=paging,
            total=total,
            filter=filter
        )

    @classmethod
    def paginated(
        cls,
        data: T,
        page: int = 1,
        limit: int = 10,
        sort: str = "id",
        order: str = "asc",
        total: int = 0,
        filter: Dict[str, Any] | None = None
    ) -> "ApiResponse[T]":
        """
        Create a paginated API response with individual pagination parameters.
        
        Args:
            data: The response data
            page: Current page number
            limit: Number of items per page
            sort: Field to sort by
            order: Sort order (asc/desc)
            total: Total number of items
            filter: Applied filters
            
        Returns:
            ApiResponse instance
        """
        paging = PagingSchema(
            page=page,
            limit=limit,
            sort=sort,
            order=order
        )
        
        if filter is None:
            filter = {}
            
        return cls(
            data=data,
            paging=paging,
            total=total,
            filter=filter
        )
    
    @classmethod
    def success_with_message(
        cls,
        message: str,
        data: T
    ) -> "ApiResponse[T]":
        """
        Create a successful API response with a message.
        
        Args:
            message: The response message
            data: The response data
            
        Returns:
            ApiResponse instance
        """
        return cls(
            message=message,
            data=data,
        )
    
