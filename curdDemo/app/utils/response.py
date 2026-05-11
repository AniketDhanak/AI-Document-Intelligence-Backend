from app.schemas.base_response import BaseResponse
from fastapi.responses import JSONResponse

def success_response(data=None, message="Success", status_code=200):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data
    )


def success_response_pagination(data=None, message="Success", status_code=200, meta=None):
    return JSONResponse(
        status_code=status_code,
        content={
            "status_code": status_code,
            "message": message,
            "data": data,
            "meta": meta
        }
    )

def error_response(message="Error", status_code=400, data=None):
    return JSONResponse(
        status_code=status_code,   
        content={
            "status_code": status_code,
            "message": message,
            "data": data
        }
    )