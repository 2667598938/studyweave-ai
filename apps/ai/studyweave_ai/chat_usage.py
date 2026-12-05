"""Normalize provider usage only for a qualified OpenAI-compatible text profile."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum


class CacheReadMode(StrEnum):
    REQUIRED_COUNT = "REQUIRED_COUNT"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class UsageStatus(StrEnum):
    KNOWN = "KNOWN"
    UNKNOWN = "UNKNOWN"


class UsageIssue(StrEnum):
    MISSING_USAGE = "MISSING_USAGE"
    INVALID_COUNTER = "INVALID_COUNTER"
    INCONSISTENT_TOTAL = "INCONSISTENT_TOTAL"
    UNKNOWN_CACHE = "UNKNOWN_CACHE"
    UNSUPPORTED_DIMENSION = "UNSUPPORTED_DIMENSION"
    INCOMPLETE_RESPONSE = "INCOMPLETE_RESPONSE"


@dataclass(frozen=True)
class ChatTextUsageProfile:
    """A reviewed capability/price mapping selected by deployment and version."""

    normalizer_revision: str
    cache_read_mode: CacheReadMode
    max_count: int

    def __post_init__(self) -> None:
        if not self.normalizer_revision or type(self.max_count) is not int or self.max_count < 1:
            raise ValueError("Usage requires a normalizer revision and positive integer bound")
        object.__setattr__(self, "cache_read_mode", CacheReadMode(self.cache_read_mode))


@dataclass(frozen=True)
class ChatTextCounters:
    uncached_input: int
    cached_input: int | None
    output: int
    reasoning_in_output: int | None


@dataclass(frozen=True)
class ChatUsageEvidence:
    normalizer_revision: str
    counters: ChatTextCounters | None
    issue: UsageIssue | None = None

    @property
    def status(self) -> UsageStatus:
        return UsageStatus.UNKNOWN if self.counters is None else UsageStatus.KNOWN


class _InvalidUsage(Exception):
    def __init__(self, issue: UsageIssue) -> None:
        self.issue = issue


def _counter(raw: object, cap: int) -> int:
    if type(raw) is not int or not 0 <= raw <= cap:
        raise _InvalidUsage(UsageIssue.INVALID_COUNTER)
    return raw


def _details(raw: object, allowed: set[str], cap: int) -> Mapping:
    if raw is None:
        return {}
    if not isinstance(raw, Mapping):
        raise _InvalidUsage(UsageIssue.INVALID_COUNTER)
    for name, count in raw.items():
        if name not in allowed and _counter(count, cap) != 0:
            raise _InvalidUsage(UsageIssue.UNSUPPORTED_DIMENSION)
    return raw


def normalize_chat_text_usage(
    usage: object, profile: ChatTextUsageProfile, *, terminal_response_verified: bool
) -> ChatUsageEvidence:
    """Keep incomplete or unmapped usage unresolved for the Core ledger."""
    revision = profile.normalizer_revision
    if terminal_response_verified is not True:
        return ChatUsageEvidence(revision, None, UsageIssue.INCOMPLETE_RESPONSE)
    if usage is None:
        return ChatUsageEvidence(revision, None, UsageIssue.MISSING_USAGE)
    if not isinstance(usage, Mapping):
        return ChatUsageEvidence(revision, None, UsageIssue.INVALID_COUNTER)

    cap = profile.max_count
    try:
        prompt = _counter(usage.get("prompt_tokens"), cap)
        completion = _counter(usage.get("completion_tokens"), cap)
        total = _counter(usage.get("total_tokens"), cap)
        if prompt + completion != total:
            raise _InvalidUsage(UsageIssue.INCONSISTENT_TOTAL)
        for name, value in usage.items():
            if name not in {
                "prompt_tokens", "completion_tokens", "total_tokens",
                "prompt_tokens_details", "completion_tokens_details",
            } and _counter(value, cap) != 0:
                raise _InvalidUsage(UsageIssue.UNSUPPORTED_DIMENSION)
        input_details = _details(usage.get("prompt_tokens_details"), {"cached_tokens"}, cap)
        output_details = _details(usage.get("completion_tokens_details"), {"reasoning_tokens"}, cap)

        cached = None
        if profile.cache_read_mode is CacheReadMode.REQUIRED_COUNT:
            if "cached_tokens" not in input_details:
                raise _InvalidUsage(UsageIssue.UNKNOWN_CACHE)
            cached = _counter(input_details["cached_tokens"], prompt)
        elif "cached_tokens" in input_details and _counter(input_details["cached_tokens"], prompt) != 0:
            raise _InvalidUsage(UsageIssue.UNSUPPORTED_DIMENSION)

        reasoning = None
        if "reasoning_tokens" in output_details:
            reasoning = _counter(output_details["reasoning_tokens"], completion)
        counters = ChatTextCounters(prompt - (cached or 0), cached, completion, reasoning)
    except _InvalidUsage as error:
        return ChatUsageEvidence(revision, None, error.issue)
    return ChatUsageEvidence(revision, counters)
