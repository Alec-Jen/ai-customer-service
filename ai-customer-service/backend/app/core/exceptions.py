from fastapi import HTTPException, status


class BaseAPIException(HTTPException):
    """基础API异常"""
    
    def __init__(
        self,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        detail: str = None,
        code: str = None
    ):
        if detail is None:
            detail = "An error occurred"
        super().__init__(status_code=status_code, detail=detail)
        self.code = code or "ERROR"


class NotFoundException(BaseAPIException):
    """资源不存在"""
    
    def __init__(self, detail: str = "Resource not found"):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=detail,
            code="NOT_FOUND"
        )


class UnauthorizedException(BaseAPIException):
    """未授权"""
    
    def __init__(self, detail: str = "Not authenticated"):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            code="UNAUTHORIZED"
        )


class ForbiddenException(BaseAPIException):
    """权限不足"""
    
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=detail,
            code="FORBIDDEN"
        )


class ValidationException(BaseAPIException):
    """数据验证失败"""
    
    def __init__(self, detail: str = "Validation error"):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail,
            code="VALIDATION_ERROR"
        )


class DuplicateException(BaseAPIException):
    """重复数据"""
    
    def __init__(self, detail: str = "Duplicate data"):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=detail,
            code="DUPLICATE"
        )


class AIException(BaseAPIException):
    """AI服务异常"""
    
    def __init__(self, detail: str = "AI service error"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail,
            code="AI_ERROR"
        )
