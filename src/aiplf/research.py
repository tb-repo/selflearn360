"""Brave LLM Context retrieval and provenance ledger for learning research."""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
import math
import os
import re

from .safety import assess

API_URL = "https://api.search.brave.com/res/v1/llm/context"
MAX_QUERY_CHARS = 600
MAX_RESPONSE_BYTES = 2_000_000


class ResearchConfigurationError(RuntimeError):
    pass


class ResearchProviderError(RuntimeError):
    pass


def _atomic_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f".{path.name}.tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ResearchProviderError(f"Research state is invalid JSON: {path.name}") from exc


def _normalise_quote(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


class ResearchService:
    """Uses Brave's pre-extracted LLM Context endpoint; API key stays in environment."""

    def __init__(self, workspace_root: Path, api_key: str | None = None):
        self.root = Path(workspace_root).expanduser().resolve()
        self.api_key = (api_key if api_key is not None else os.getenv("BRAVE_SEARCH_API_KEY", "")).strip()

    def _subject(self, subject_id: str) -> Path:
        from .workspace import slugify
        path = (self.root / slugify(subject_id)).resolve()
        if path.parent != self.root or not path.is_dir():
            raise ValueError("Learning journey was not found.")
        return path

    @staticmethod
    def _source_id(url: str) -> str:
        return "src_" + sha256(url.encode("utf-8")).hexdigest()[:16]

    def research(self, subject_id: str, query: str, country: str = "IN", max_tokens: int = 4096) -> dict[str, Any]:
        safety = assess(query)
        if safety.status == "block":
            return {"status": "blocked", "reason": safety.reason, "safe_alternative": safety.safe_alternative}
        if safety.status == "restrict":
            return {"status": "safety_review_required", "reason": safety.reason, "safe_alternative": safety.safe_alternative}
        if not self.api_key:
            raise ResearchConfigurationError(
                "BRAVE_SEARCH_API_KEY is not configured. Add it to the local environment; never put it in learner files."
            )
        if not query.strip() or len(query) > MAX_QUERY_CHARS:
            raise ValueError("Query must contain 1–600 characters.")
        if not re.fullmatch(r"[A-Z]{2}", country):
            raise ValueError("country must be a two-letter uppercase country code.")
        if max_tokens < 1024 or max_tokens > 16384:
            raise ValueError("max_tokens must be between 1024 and 16384.")
        path = self._subject(subject_id)
        payload = {
            "q": query.strip(),
            "country": country,
            "search_lang": "en",
            "maximum_number_of_tokens": max_tokens,
            "context_threshold_mode": "balanced",
            "enable_source_metadata": True,
            "include_fetch_metadata": True,
        }
        request = Request(
            API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Accept": "application/json",
                "Content-Type": "application/json",
                "X-Subscription-Token": self.api_key,
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=35) as response:
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if len(body) > MAX_RESPONSE_BYTES:
                    raise ResearchProviderError("Research response exceeded the 2 MB safety limit.")
                response_data = json.loads(body.decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read(2048).decode("utf-8", errors="replace")
            raise ResearchProviderError(f"Brave Search API returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise ResearchProviderError(f"Research provider request failed: {exc}") from exc

        grounding = response_data.get("grounding", {}).get("generic", [])
        source_metadata = response_data.get("sources", {})
        now = datetime.now(timezone.utc).isoformat()
        sources_file = path / "RESEARCH_SOURCES.json"
        sources = _load_json(sources_file, [])
        by_url = {item.get("url"): item for item in sources}
        added = []
        for item in grounding:
            url = item.get("url", "").strip()
            if not url.startswith(("https://", "http://")):
                continue
            metadata = source_metadata.get(url, {})
            snippets = [str(s).strip() for s in item.get("snippets", []) if str(s).strip()]
            record = {
                "source_id": self._source_id(url),
                "url": url,
                "title": item.get("title") or metadata.get("title") or url,
                "domain": metadata.get("hostname") or "",
                "age": metadata.get("age") or [],
                "description": metadata.get("description") or "",
                "snippets": snippets,
                "fetched_content_timestamp": metadata.get("fetched_content_timestamp"),
                "retrieved_at": now,
                "provider": "Brave Search LLM Context",
                "query": query.strip(),
                "verification_status": "retrieved_not_fact_checked",
                "authority_status": "not_assessed",
            }
            previous = by_url.get(url)
            if previous:
                previous.update(record)
            else:
                sources.append(record)
                by_url[url] = record
                added.append(record["source_id"])
        _atomic_json(sources_file, sources)
        _refresh_research_register(path, sources)
        return {
            "status": "completed",
            "query": query.strip(),
            "sources_added": len(added),
            "source_ids": [self._source_id(item.get("url", "")) for item in grounding if item.get("url", "").startswith(("https://", "http://"))],
            "sources": [by_url[item["url"]] for item in grounding if item.get("url") in by_url],
            "note": "Retrieved snippets are research material, not verified claims. Record claim-level evidence only after reviewing exact source passages.",
        }

    def list_sources(self, subject_id: str) -> dict[str, Any]:
        path = self._subject(subject_id)
        sources = _load_json(path / "RESEARCH_SOURCES.json", [])
        return {"status": "found", "count": len(sources), "sources": sources}

    def get_source(self, subject_id: str, source_id: str) -> dict[str, Any]:
        sources = self.list_sources(subject_id)["sources"]
        source = next((item for item in sources if item.get("source_id") == source_id), None)
        return {"status": "found", "source": source} if source else {"status": "not_found", "source_id": source_id}

    def record_claim_evidence(
        self, subject_id: str, claim: str, source_id: str, exact_quote: str,
        assessment: str, rationale: str,
    ) -> dict[str, Any]:
        path = self._subject(subject_id)
        allowed = {"supports", "contradicts", "context_only", "insufficient"}
        if not claim.strip() or not exact_quote.strip() or not rationale.strip() or assessment not in allowed:
            return {"status": "invalid", "message": "Provide claim, exact quote, rationale and assessment: supports, contradicts, context_only or insufficient."}
        source_result = self.get_source(subject_id, source_id)
        if source_result["status"] != "found":
            return {"status": "source_not_found", "source_id": source_id}
        source = source_result["source"]
        quote = _normalise_quote(exact_quote)
        content = _normalise_quote(" ".join(source.get("snippets", [])))
        if quote not in content:
            return {
                "status": "quote_not_found",
                "message": "The exact quote was not found in the stored source snippets. Retrieve more source content or correct the quotation.",
            }
        evidence_file = path / "CLAIM_EVIDENCE.json"
        evidence = _load_json(evidence_file, [])
        record = {
            "evidence_id": "ev_" + sha256(f"{claim}|{source_id}|{quote}".encode("utf-8")).hexdigest()[:16],
            "claim": claim.strip(),
            "source_id": source_id,
            "source_url": source["url"],
            "source_title": source["title"],
            "exact_quote": quote,
            "assessment": assessment,
            "rationale": rationale.strip(),
            "reviewer": "connected_ai_host",
            "review_status": "host_assessed_not_independently_verified",
            "recorded_at": datetime.now(timezone.utc).isoformat(),
        }
        evidence.append(record)
        _atomic_json(evidence_file, evidence)
        return {"status": "recorded", **record}


def _refresh_research_register(path: Path, sources: list[dict[str, Any]]) -> None:
    rows = [
        "| {id} | {title} | {url} | Brave LLM Context | {checked} | {query} | Retrieved; claim verification pending |".format(
            id=item["source_id"],
            title=str(item["title"]).replace("|", "\\|"),
            url=item["url"],
            checked=item["retrieved_at"][:10],
            query=str(item["query"]).replace("|", "\\|"),
        )
        for item in sources
    ]
    content = (
        f"# Research register — {path.name}\n\n"
        "Machine-retrieved source index. The manually curated SOURCE_REGISTER.md is not modified. "
        "Retrieval is not fact-checking; see CLAIM_EVIDENCE.json for host-assessed claim-to-quote links.\n\n"
        "| ID | Title | URL | Provider | Date retrieved | Query | Verification status |\n"
        "|---|---|---|---|---|---|---|\n"
        + ("\n".join(rows) if rows else "No sources retrieved yet.")
        + "\n"
    )
    temp = path / ".RESEARCH_REGISTER.md.tmp"
    temp.write_text(content, encoding="utf-8")
    temp.replace(path / "RESEARCH_REGISTER.md")
