"""Simulated browser tools. No real browser or network request is ever used."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote, urlsplit

from pydantic import Field, field_validator

from sunday.core.schemas import PermissionLevel, StrictModel, ToolCategory, ToolSpec
from sunday.tools.base import BrowserTab, SimulationState, validate_public_http_url


class BrowserOpenArgs(StrictModel):
    url: str = Field(min_length=1, max_length=300)

    @field_validator("url")
    @classmethod
    def _public_url(cls, value: str) -> str:
        return validate_public_http_url(value)


class BrowserSearchArgs(StrictModel):
    query: str = Field(min_length=1, max_length=200)


class BrowserTabArgs(StrictModel):
    tab_id: str = Field(min_length=1, max_length=20, pattern=r"^tab[0-9]+$")


def _open(state: SimulationState, args: BrowserOpenArgs) -> dict[str, Any]:
    tab_id = state.next_tab_id()
    host = urlsplit(args.url).hostname or "page"
    state.tabs[tab_id] = BrowserTab(
        tab_id=tab_id,
        url=args.url,
        title=f"Simulated page: {host}",
        content=f"Simulated content for {args.url}. This is synthetic text, not the real web.",
    )
    return {"tab_id": tab_id, "url": args.url, "title": state.tabs[tab_id].title}


def _verify_open(
    state: SimulationState, args: BrowserOpenArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    tab_id = observation.get("tab_id")
    tab = state.tabs.get(tab_id) if isinstance(tab_id, str) else None
    ok = tab is not None and tab.url == args.url
    return ok, {"tab_exists": tab is not None}, "tab opened" if ok else "tab missing"


def _search(state: SimulationState, args: BrowserSearchArgs) -> dict[str, Any]:
    tab_id = state.next_tab_id()
    url = f"https://search.example/?q={quote(args.query)}"
    content = (
        f"Simulated search results for {args.query!r}:\n"
        f"1. {args.query} - overview\n"
        f"2. {args.query} - tutorial\n"
        f"3. {args.query} - reference\n"
    )
    state.tabs[tab_id] = BrowserTab(
        tab_id=tab_id, url=url, title=f"Search results: {args.query}", content=content
    )
    return {"tab_id": tab_id, "query": args.query, "title": state.tabs[tab_id].title}


def _verify_search(
    state: SimulationState, args: BrowserSearchArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    tab_id = observation.get("tab_id")
    tab = state.tabs.get(tab_id) if isinstance(tab_id, str) else None
    ok = tab is not None and tab.title == f"Search results: {args.query}"
    return ok, {"tab_exists": tab is not None}, "search tab verified"


def _read(state: SimulationState, args: BrowserTabArgs) -> dict[str, Any]:
    tab = state.tabs.get(args.tab_id)
    if tab is None:
        raise ValueError(f"Unknown simulated tab {args.tab_id}.")
    return {"tab_id": tab.tab_id, "url": tab.url, "content": tab.content}


def _verify_read(
    state: SimulationState, args: BrowserTabArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    tab = state.tabs.get(args.tab_id)
    ok = tab is not None and observation.get("content") == tab.content
    return ok, {"tab_exists": tab is not None}, "page content verified"


def _summarize(state: SimulationState, args: BrowserTabArgs) -> dict[str, Any]:
    tab = state.tabs.get(args.tab_id)
    if tab is None:
        raise ValueError(f"Unknown simulated tab {args.tab_id}.")
    normalized = " ".join(tab.content.split())
    return {"tab_id": tab.tab_id, "summary": normalized[:200]}


def _verify_summarize(
    state: SimulationState, args: BrowserTabArgs, observation: dict[str, Any]
) -> tuple[bool, dict[str, Any], str]:
    tab = state.tabs.get(args.tab_id)
    summary = observation.get("summary")
    ok = (
        tab is not None
        and isinstance(summary, str)
        and bool(summary)
        and summary in " ".join(tab.content.split())
    )
    return ok, {"summary_in_page": ok}, "summary grounded in the page"


def build_specs() -> list[ToolSpec]:
    return [
        ToolSpec(
            tool_id="browser.open",
            name="Open web page",
            description=(
                "Open a public http(s) URL in the simulated browser. Use for explicit URLs, "
                "including when the user says to open them in Brave."
            ),
            category=ToolCategory.BROWSER,
            risk=PermissionLevel.ALLOW,
            args_model=BrowserOpenArgs,
            execute=_open,
            verify=_verify_open,
            verification="The simulated tab exists with the requested URL.",
            output_fields=("tab_id", "url", "title"),
        ),
        ToolSpec(
            tool_id="browser.search",
            name="Web search",
            description="Run a public web search in the simulated browser.",
            category=ToolCategory.BROWSER,
            risk=PermissionLevel.ALLOW,
            args_model=BrowserSearchArgs,
            execute=_search,
            verify=_verify_search,
            verification="The simulated search tab exists for the requested query.",
            output_fields=("tab_id", "query", "title"),
        ),
        ToolSpec(
            tool_id="browser.read",
            name="Read tab",
            description="Read the synthetic content of an open simulated tab.",
            category=ToolCategory.BROWSER,
            risk=PermissionLevel.ALLOW,
            args_model=BrowserTabArgs,
            execute=_read,
            verify=_verify_read,
            preconditions=("The tab exists.",),
            verification="The returned content matches the simulated tab content.",
            output_fields=("tab_id", "url", "content"),
        ),
        ToolSpec(
            tool_id="browser.summarize",
            name="Summarize tab",
            description="Summarize the synthetic content of an open simulated tab.",
            category=ToolCategory.BROWSER,
            risk=PermissionLevel.ALLOW,
            args_model=BrowserTabArgs,
            execute=_summarize,
            verify=_verify_summarize,
            preconditions=("The tab exists.",),
            verification="The summary is grounded in the simulated page content.",
            output_fields=("tab_id", "summary"),
        ),
    ]
