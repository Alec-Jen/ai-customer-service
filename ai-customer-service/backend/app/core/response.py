from typing import Any, Optional
from pydantic import BaseModel


class ResponseModel(BaseModel):
    """统一响应模型"""
    code: int = 200
    msg: str = "Success"
    data: Optional[Any] = None


class PageResponse(BaseModel):
    """分页响应模型"""
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int


def success_response(data: Any = None, msg: str = "Success") -> dict:
    """成功响应"""
    return {
        "code": 200,
        "msg": msg,
        "data": data
    }


def error_response(msg: str = "Error", code: int = 400, data: Any = None) -> dict:
    """错误响应"""
    return {
        "code": code,
        "msg": msg,
        "data": data
    }


def page_response(items: list, total: int, page: int, page_size: int) -> dict:
    """分页响应"""
    total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
    return {
        "code": 200,
        "msg": "Success",
        "data": {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    }
