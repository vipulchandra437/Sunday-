"""Authenticated development API, simulation-only. No provider or device adapter."""
from __future__ import annotations

import hmac
import os
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from sunday_v2.contracts import EmptyRequest, PreviewRequest, TaskView
from sunday_v2.durable import DurableSimulationService, StorageUnavailable
from sunday_v2.simulation import (
    CapacityExceeded, InvalidState, SimulationService, UnknownTask, UnsupportedCommand,
)


def create_app(token: str, *, service: SimulationService | DurableSimulationService | None = None) -> FastAPI:
    if not token.isascii() or len(token) < 32 or any(c.isspace() for c in token):
        raise ValueError("A non-default ASCII development token of at least 32 characters is required.")
    agent = service or SimulationService()
    # Disable public docs to avoid implying this private dev stub is a production API.
    app = FastAPI(title="SUNDAY V2 Simulation", docs_url=None, redoc_url=None, openapi_url=None)

    def require_owner(authorization: Annotated[str | None, Header()] = None) -> None:
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(401, "Authentication required.")
        supplied = authorization[7:]
        if not supplied.isascii() or not hmac.compare_digest(supplied, token):
            raise HTTPException(401, "Authentication required.")

    @app.exception_handler(RequestValidationError)
    async def invalid_request(_request: Request, _exc: RequestValidationError):
        # Avoid echoing raw commands or malformed body content.
        return JSONResponse(status_code=422, content={"detail": "Invalid request."})

    auth = [Depends(require_owner)]

    @app.get("/health", dependencies=auth)
    def health() -> dict[str, object]:
        result: dict[str, object] = {"status": "ready", "simulation_only": True,
                                    "cloud_ai_enabled": False, "device_connected": False}
        if isinstance(agent, DurableSimulationService):
            translate(agent.check_ready)
            result["task_storage"] = "sqlite"
        return result

    def translate(call, *args):
        try:
            return call(*args)
        except UnsupportedCommand as exc:
            raise HTTPException(422, str(exc)) from None
        except UnknownTask as exc:
            raise HTTPException(404, str(exc)) from None
        except InvalidState as exc:
            raise HTTPException(409, str(exc)) from None
        except CapacityExceeded as exc:
            raise HTTPException(503, str(exc)) from None
        except StorageUnavailable:
            raise HTTPException(503, "Simulation storage unavailable.") from None

    @app.post("/tasks/preview", dependencies=auth, response_model=TaskView)
    def preview(body: PreviewRequest) -> TaskView:
        return translate(agent.preview, body.command)

    @app.get("/tasks", dependencies=auth, response_model=list[TaskView])
    def list_tasks() -> list[TaskView]:
        return translate(agent.list_tasks)

    @app.get("/tasks/{task_id}", dependencies=auth, response_model=TaskView)
    def status(task_id: str) -> TaskView:
        return translate(agent.status, task_id)

    @app.post("/tasks/{task_id}/simulate", dependencies=auth, response_model=TaskView)
    def simulate(task_id: str, body: EmptyRequest | None = None) -> TaskView:
        return translate(agent.execute, task_id)

    @app.post("/tasks/{task_id}/cancel", dependencies=auth, response_model=TaskView)
    def cancel(task_id: str, body: EmptyRequest | None = None) -> TaskView:
        return translate(agent.cancel, task_id)

    return app


def create_app_from_env() -> FastAPI:
    """Explicit developer launch only; never a default embedded secret."""
    token = os.environ.get("SUNDAY_V2_DEV_TOKEN", "")
    if not token.isascii() or len(token) < 32 or any(c.isspace() for c in token):
        raise ValueError("A non-default ASCII development token of at least 32 characters is required.")
    service = DurableSimulationService(
        os.environ.get("SUNDAY_V2_DB_PATH", ""),
        owner_id=os.environ.get("SUNDAY_V2_DEV_OWNER_ID", ""),
    )
    return create_app(token, service=service)
