from __future__ import annotations

from typing import Any

from .core import NAOSAgent, _EngineStub, _RouterStub
from .result import AgentResult


class SafeExecutor:
    def __init__(self, agent: NAOSAgent | None = None) -> None:
        self.agent = agent or NAOSAgent()
        self.suite_name = "agent_stabilization"
        self.results: list[dict[str, Any]] = []

    def _record(self, case: str, payload: dict[str, Any]) -> None:
        self.results.append({"case": case, **payload})

    def run_case(self, case: str, input_data: dict[str, Any]) -> AgentResult:
        result = self.agent.run(input_data)
        self._record(case, result.to_dict())
        return result

    def run_suite(self, cases: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
        self.results = []
        outputs: list[dict[str, Any]] = []
        for case, payload in cases.items():
            result = self.run_case(case, payload)
            outputs.append(result.to_dict())
        return outputs
