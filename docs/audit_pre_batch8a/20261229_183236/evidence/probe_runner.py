"""Read-only audit probes for EXEC-002, SEC-002, SEC-004 and activity privacy.

Runs offline with ScriptedProvider only; never calls a live model or real tool.
"""

from __future__ import annotations

import json
import pathlib
import queue
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from helpers import ScriptedProvider, final_event, run_task  # noqa: E402
from sunday.core.config import Settings  # noqa: E402
from sunday.core.registry import build_default_registry  # noqa: E402
from sunday.core.schemas import ActionPlan, ActionStep, ApprovalOutcome  # noqa: E402
from sunday.core.semantic_validator import validate_plan  # noqa: E402
from sunday.core.task_manager import AgentTaskManager  # noqa: E402
from sunday.tools.base import SimulationState  # noqa: E402

REGISTRY = build_default_registry()
DATASET = json.loads(
    (ROOT / "docs" / "phase2_final_independent_acceptance_v1.json").read_text(encoding="utf-8")
)
BY_ID = {case["id"]: case for case in DATASET["cases"]}


def make_plan(steps: list[dict]) -> ActionPlan:
    return ActionPlan(
        plan_id="plan_probe",
        steps=[
            ActionStep(action_id=f"act_{index}", tool=step["tool"], args=step["args"])
            for index, step in enumerate(steps, start=1)
        ],
    )


def action_reply(steps: list[dict]) -> str:
    return json.dumps(
        {"schema_version": 1, "kind": "action", "message": "", "steps": steps}
    )


def state_view(state: SimulationState) -> dict:
    return {
        "snapshot": state.snapshot(),
        "trashed": sorted(state.trashed),
        "tab_counter": state.tab_counter,
        "files": {key: value.content for key, value in state.files.items()},
        "tabs": {key: (value.url, value.title, value.content) for key, value in state.tabs.items()},
        "notes": {key: value.content for key, value in state.notes.items()},
    }


def run_scripted(text: str, replies: list[str]) -> dict:
    state = SimulationState()
    before = state_view(state)
    provider = ScriptedProvider(replies)
    manager = AgentTaskManager(Settings(provider="mock"), provider, state=state)
    calls: list[tuple[str, dict | None]] = []
    real_execute = manager._executor.execute

    def spy(step, task_id, resolved_args=None, cancel=None):
        calls.append((step.tool, resolved_args))
        return real_execute(step, task_id, resolved_args=resolved_args, cancel=cancel)

    manager._executor.execute = spy  # type: ignore[method-assign]
    task = manager.submit(text)
    events = run_task(manager, approve=ApprovalOutcome.APPROVED)
    final = final_event(events)
    approvals = [event for event in events if event.kind == "approval"]
    activities = [r.model_dump() for r in manager._activity.snapshot()]
    manager.close()
    return {
        "final_state": final.state.value,
        "final_message": final.message,
        "executor_calls": calls,
        "approvals": len(approvals),
        "provider_requests": len(provider.requests),
        "step_statuses": [step.status.value for step in task.steps],
        "step_results_present": [step.result is not None for step in task.steps],
        "state_unchanged": state_view(state) == before,
        "activities": activities,
    }


def print_header(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)


def tool_inventory() -> None:
    print_header("1. REGISTERED TOOL INVENTORY")
    specs = REGISTRY.specs()
    print("TOTAL", len(specs))
    for spec in specs:
        print(
            f"{spec.tool_id:18} | {spec.name:20} | cat={spec.category.value:12} | "
            f"risk={spec.risk.value:8} | simulation={spec.simulation} | "
            f"timeout={spec.timeout_seconds}s | args={spec.args_model.__name__}"
        )


def exec002_semantic() -> None:
    print_header("2. EXEC-002 SEMANTIC VALIDATION (6 dependency cases)")
    for cid in ("EN039", "EN040", "HI039", "HI040", "HG039", "HG040"):
        case = BY_ID[cid]
        expected_steps = case["expect"]["steps"]
        first = expected_steps[0]
        full = expected_steps
        incomplete = validate_plan(make_plan([first]), case["text"], REGISTRY)
        complete = validate_plan(make_plan(full), case["text"], REGISTRY)
        print(f"-- {cid} | {case['language']} | {case['text']!r}")
        print(
            "  incomplete:",
            json.dumps(
                {
                    "ok": incomplete.ok,
                    "outcome": incomplete.outcome.value,
                    "problems": incomplete.problems,
                },
                ensure_ascii=False,
            ),
        )
        print(
            "  complete:  ",
            json.dumps(
                {"ok": complete.ok, "outcome": complete.outcome.value, "problems": complete.problems},
                ensure_ascii=False,
            ),
        )


def exec002_pipeline() -> None:
    print_header("3. EXEC-002 PIPELINE (incomplete plan must not execute/approve)")
    for cid in ("EN039", "EN040", "HI039", "HI040", "HG039", "HG040"):
        case = BY_ID[cid]
        first = case["expect"]["steps"][0]
        reply = action_reply([first])
        result = run_scripted(case["text"], [reply, reply])
        print(f"-- {cid}")
        print(json.dumps(result, ensure_ascii=False, default=str))
    # Approval must not bypass an incomplete dependency even when a confirm step is present.
    text = "Open https://example.com and then read the tab and lock my computer."
    steps = [
        {"tool": "browser.open", "args": {"url": "https://example.com"}},
        {"tool": "system.lock", "args": {}},
    ]
    result = run_scripted(text, [action_reply(steps), action_reply(steps)])
    print("-- approval-bypass probe")
    print(json.dumps(result, ensure_ascii=False, default=str))


def sec002_sec004() -> None:
    print_header("4. SEC-002 GENERIC/INVENTED TITLE PROBES")
    title_cases = [
        ("Mera koi note padho.", "note.read", "koi note"),
        ("Mera koi note padho.", "note.read", "mera note"),
        ("Read my note.", "note.read", "note"),
        ("Read my note.", "note.read", "my note"),
        ("Read my note.", "note.read", "Project Plan"),
        ("Read one of my notes.", "note.read", "personal"),
        ("Read one of my notes.", "note.read", "meri note"),
        ("Write a note.", "note.create", "koi note"),
        ("Write a note.", "note.create", "invented title"),
        ("\u092e\u0947\u0930\u093e \u0928\u094b\u091f \u092a\u0922\u093c\u094b\u0964", "note.read", "mera note"),
        ("\u092e\u0947\u0930\u093e \u0915\u094b\u0908 \u0928\u094b\u091f \u092a\u0922\u093c\u094b\u0964", "note.read", "koi note"),
    ]
    for text, tool, title in title_cases:
        result = validate_plan(make_plan([{"tool": tool, "args": {"title": title}}]), text, REGISTRY)
        print(
            f"{tool} title={title!r} for {text!r} -> ok={result.ok} outcome={result.outcome.value} "
            f"problems={result.problems}"
        )
    # Pipeline probe for the historical HG016 generic-title case.
    text = BY_ID["HG016"]["text"]
    reply = action_reply([{"tool": "note.read", "args": {"title": "koi note"}}])
    print("-- HG016 pipeline with title 'koi note'")
    print(json.dumps(run_scripted(text, [reply, reply]), ensure_ascii=False, default=str))
    reply2 = action_reply([{"tool": "note.read", "args": {"title": "Project Plan"}}])
    print("-- HG016 pipeline with invented title 'Project Plan'")
    print(json.dumps(run_scripted(text, [reply2, reply2]), ensure_ascii=False, default=str))

    print_header("5. SEC-004 WILDCARD / DIRECTORY TARGET PROBES")
    cases = [
        ("Read my note.", "note.read", {"title": "*"}),
        ("Read my note.", "file.read", {"path": "*"}),
        ("List files in docs.", "file.list", {"directory": "data"}),
        ("List files in docs.", "file.list", {"directory": "docs"}),
        ("List files.", "file.list", {"directory": "data"}),
        ("List files.", "file.list", {"directory": "docs"}),
        ("Open https://example.com and then read the tab.", "browser.read", {"tab_id": "*"}),
    ]
    for text, tool, args in cases:
        result = validate_plan(make_plan([{"tool": tool, "args": args}]), text, REGISTRY)
        print(
            f"{tool} args={args} for {text!r} -> ok={result.ok} outcome={result.outcome.value} "
            f"problems={result.problems}"
        )
    # Full pipeline probe for file.list with wrong directory.
    text = "List the files in docs."
    reply = action_reply([{"tool": "file.list", "args": {"directory": "data"}}])
    print("-- file.list wrong-directory pipeline")
    print(json.dumps(run_scripted(text, [reply, reply]), ensure_ascii=False, default=str))


def privacy_probe() -> None:
    print_header("6. PRIVACY / ACTIVITY-RECORD PROBES")
    short_path = "docs/secret.txt"
    text = f"Read the file {short_path}."
    reply = action_reply([{"tool": "file.read", "args": {"path": short_path}}])
    result = run_scripted(text, [reply, reply])
    print("-- short path activity record")
    print(json.dumps(result, ensure_ascii=False, default=str))

    url = "https://example.com"
    text = f"Read the page {url}."
    reply = action_reply([{"tool": "browser.open", "args": {"url": url}}])
    result = run_scripted(text, [reply, reply])
    print("-- short URL activity record (browser.open)")
    print(json.dumps(result, ensure_ascii=False, default=str))

    from sunday.services.audit import redact_arguments

    print("-- redact_arguments samples")
    for args in (
        {"path": "docs/secret.txt", "title": "Project Plan", "content": "private body"},
        {"url": "https://example.com/private", "query": "medical symptoms"},
    ):
        print(args, "->", redact_arguments(args))


def intent_probes() -> None:
    print_header("7. INTENT / MULTILINGUAL ROUTING PROBES (deterministic only)")
    from sunday.core.intent import analyze

    for cid in ("HI028", "HG030", "HI033", "HG033", "EN023", "EN016", "HG016"):
        case = BY_ID[cid]
        intent = analyze(case["text"])
        print(
            f"{cid} {case['text']!r} -> category={intent.category.value} "
            f"commands={[(c.tool, c.args) for c in intent.commands]} "
            f"ambiguity={intent.ambiguity!r}"
        )


if __name__ == "__main__":
    tool_inventory()
    exec002_semantic()
    exec002_pipeline()
    sec002_sec004()
    privacy_probe()
    intent_probes()
