import logging

from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework import status

logger = logging.getLogger("website.api")


def api_exception_handler(exc, context):
    """
    DRF exception handler that logs every failure and never lets an unexpected
    exception disappear without a traceback or a JSON response.
    """
    response = drf_exception_handler(exc, context)
    view = context.get("view")
    request = context.get("request")
    location = f"{getattr(view, '__class__', type(view)).__name__} {getattr(request, 'method', '?')} {getattr(request, 'path', '?')}"

    if response is not None:
        logger.warning("%s -> %s: %s", location, response.status_code, exc)
        return response

    logger.exception("Unhandled exception in %s", location)
    return Response(
        {"detail": "An unexpected server error occurred."},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
