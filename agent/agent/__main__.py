from __future__ import annotations

import json
import sys
import time
import importlib.util
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent

sys.path.insert(0, str(HERE))

from agent.result import AgentResult
from agent.safe_executor import SafeExecutor


class CaptureEngine:
    def __init__(self, behavior):
        self.behavior = behavior

    def execute(self, input_data: dict, route: str) -> Any:
        return self.behavior(input_data, route)


class CaptureRouter:
    def __init__(self, selected_route="default"):
        self.selected_route = selected_route

    def select(self, input_data: dict) -> str:
        return self.selected_route


class CrashingRouter:
    def select(self, input_data: dict) -> str:
        raise RuntimeError("router_failure")


cases = {
    "normal_input": {
        "input": {"text": "hello"},
        "router": CaptureRouter("task.route.normal"),
        "engine": CaptureEngine(lambda inp, route: "ok"),
    },
    "empty_result_none": {
        "input": {"text": "hello"},
        "router": CaptureRouter("task.route.none"),
        "engine": CaptureEngine(lambda inp, route: None),
    },
    "string_result": {
        "input": {"text": "hello"},
        "router": CaptureRouter("task.route.str"),
        "engine": CaptureEngine(lambda inp, route: "legacy_string"),
    },
    "exception_flow": {
        "input": {"text": "hello"},
        "router": CaptureRouter("task.route.exc"),
        "engine": CaptureEngine(lambda inp, route: (_ for _ in ()).throw(ValueError("engine_error"))),
    },
    "invalid_input": {
        "input": "not_a_dict",
        "router": CaptureRouter("task.route.invalid"),
        "engine": CaptureEngine(lambda inp, route: "unused"),
    },
    "router_failure_fallback": {
        "input": {"text": "hello"},
        "router": CrashingRouter(),
        "engine": CaptureEngine(lambda inp, route: "fallback_ok"),
    },
}


def build_agent(entry):
    router = entry["router"]
    engine = entry["engine"]
    return NAOSAgent(engine=engine, router=router)


executor = SafeExecutor()
raw_outputs = []
for case, entry in cases.items():
    agent = build_agent(entry)
    executor.agent = agent
    result = executor.run_case(case, entry["input"])
    raw_outputs.append(result.to_dict())


passed = sum(1 for item in raw_outputs if item.get("status") == "success")
failed = len(raw_outputs) - passed
status = "PASS" if failed == 0 else "PARTIAL"

report = {
    "checked_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    "suite": "agent_stabilization",
    "status": status,
    "passed": passed,
    "failed": failed,
    "results": raw_outputs,
    "constraints": [
        "NO_CORE_MODIFICATIONS",
        "NO_RUNTIME_CHANGES",
        "NO_SOURCE_REWRITE"
    ],
}


report_path = Path.home() / ".hermes" / "NAOS" / "reports" / "agent_stability_report.json"
report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(report_path)
print(json.dumps(report, ensure_ascii=False, indent=2))
