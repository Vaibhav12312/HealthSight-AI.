import logging
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


class DomainValidationError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Validation failed."
    default_code = "domain_validation_error"


class ClinicalSafetyError(APIException):
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Clinical safety constraint violated."
    default_code = "clinical_safety_error"


class VectorStoreUnavailableError(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = "Vector knowledge store is currently unavailable."
    default_code = "vector_store_unavailable"


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    request = context.get("request")
    request_id = getattr(request, "request_id", None) if request else None

    if response is not None:
        detail = response.data
        message = "Request failed."
        if isinstance(detail, dict) and "detail" in detail:
            message = str(detail["detail"])
        elif isinstance(detail, list) and detail:
            message = str(detail[0])

        response.data = {
            "success": False,
            "error": {
                "status_code": response.status_code,
                "message": message,
                "details": detail,
                "request_id": request_id,
            },
        }
        return response

    logger.exception("Unhandled server exception (request_id=%s)", request_id)
    return Response(
        {
            "success": False,
            "error": {
                "status_code": status.HTTP_500_INTERNAL_SERVER_ERROR,
                "message": "An unexpected internal server error occurred.",
                "request_id": request_id,
            },
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
