from typing import Generic, TypeVar, List, Any
from pydantic import BaseModel

T = TypeVar("T")

class SuccessResponseSchema(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Operation successful"
    data: T

class ErrorResponseSchema(BaseModel):
    success: bool = False
    message: str = "Operation failed"
    errors: List[str] = []
