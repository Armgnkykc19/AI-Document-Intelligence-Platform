from typing import Any

from fastapi import APIRouter, Response, status

from app.services.database_service import DatabaseService


router = APIRouter(
    tags=["Health"],
)


@router.get("/health")
def health_check() -> dict[str, str]:
    """
    Liveness endpoint.

    Confirms that the API process is running and able to serve requests.
    """
    return {
        "status": "healthy",
    }


@router.get("/ready")
def readiness_check(response: Response) -> dict[str, Any]:
    """
    Readiness endpoint.

    Confirms that the application can access its required database.
    """
    database_available = DatabaseService.is_database_available()

    checks = {
        "database": database_available,
    }

    if not database_available:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

        return {
            "status": "not_ready",
            "checks": checks,
        }

    return {
        "status": "ready",
        "checks": checks,
    }
