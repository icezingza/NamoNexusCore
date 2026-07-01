from __future__ import annotations

from typing import Any

from .result import AgentResult


class _EngineStub:
    def execute(self, input_data: dict, route: str) -> Any:
        raise NotImplementedError


class _RouterStub:
    def select(self, input_data: dict) -> str:
        raise NotImplementedError


class NAOSAgent:
    def __init__(self, engine: _EngineStub | None = None, router: _RouterStub | None = None) -> None:
        self.engine = engine or _EngineStub()
        self.router = router or _RouterStub()

    def run(self, input_data: dict) -> AgentResult:
        try:
            if not isinstance(input_data, dict):
                return AgentResult(status="error", error="invalid_input", meta={"expected": "dict"})

            route = "default"
            try:
                route = self.router.select(input_data)
            except Exception:
                route = "default"

            result = self.engine.execute(input_data, route=route)

            if result is None:
                return AgentResult(status="success", data="", meta={"route": route, "source": "engine_none_fallback"})

            if isinstance(result, str):
                return AgentResult(status="success", data=result, meta={"route": route, "source": "engine_str"})

            return AgentResult(status="success", data=str(result), meta={"route": route, "source": "engine_object"})

        except Exception as exc:  # pragma: no cover - fail-safe boundary
            return AgentResult(status="error", error=str(exc), meta={"route": route if 'route' in locals() else None})
