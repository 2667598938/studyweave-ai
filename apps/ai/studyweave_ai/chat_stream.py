"""Read bounded Chat Completions SSE frames and qualify the terminal usage."""

import json
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from enum import StrEnum

from .chat_usage import ChatTextUsageProfile, ChatUsageEvidence, normalize_chat_text_usage


class StreamIssue(StrEnum):
    FRAME_TOO_LARGE = "FRAME_TOO_LARGE"
    TRUNCATED = "TRUNCATED"
    INVALID_EVENT = "INVALID_EVENT"
    IDENTITY_MISMATCH = "IDENTITY_MISMATCH"
    UPSTREAM_ERROR = "UPSTREAM_ERROR"
    TRANSPORT_INTERRUPTED = "TRANSPORT_INTERRUPTED"


class _StreamFailure(Exception):
    def __init__(self, issue: StreamIssue) -> None:
        self.issue = issue


@dataclass(frozen=True)
class ChatStreamEvidence:
    response_id: str | None
    finish_reason: str | None
    usage: ChatUsageEvidence
    issue: StreamIssue | None


@dataclass(frozen=True)
class ChatTextDelta:
    role: str | None
    content: str | None
    refusal: str | None


def _sse_data(chunks: Iterable[bytes], max_frame_bytes: int, max_stream_bytes: int) -> Iterator[bytes]:
    line = bytearray()
    data: list[bytes] = []
    frame_size = 0
    skip_lf = False
    received = 0
    for chunk in chunks:
        received += len(chunk)
        if received > max_stream_bytes:
            raise _StreamFailure(StreamIssue.FRAME_TOO_LARGE)
        for byte in chunk:
            if skip_lf:
                skip_lf = False
                if byte == 10:
                    continue
            frame_size += 1
            if frame_size > max_frame_bytes:
                raise _StreamFailure(StreamIssue.FRAME_TOO_LARGE)
            if byte not in (10, 13):
                line.append(byte)
                continue
            skip_lf = byte == 13
            if not line:
                if data:
                    yield b"\n".join(data)
                    data.clear()
                frame_size = 0
                continue
            field, _, value = bytes(line).partition(b":")
            if field == b"data":
                data.append(value.removeprefix(b" "))
            line.clear()
    if line or data:
        raise _StreamFailure(StreamIssue.TRUNCATED)


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return obj


def _reject_constant(_: str) -> None:
    raise ValueError("Invalid JSON numeric constant")


def _text_delta(value: object) -> bool:
    if not isinstance(value, dict) or value.get("role") not in (None, "assistant"):
        return False
    for field, item in value.items():
        if field == "role" or item is None:
            continue
        if field not in {"content", "refusal"} or not isinstance(item, str):
            return False
    return True


def inspect_chat_text_stream(
    chunks: Iterable[bytes], profile: ChatTextUsageProfile, *,
    expected_model: str, max_frame_bytes: int = 1_048_576,
) -> ChatStreamEvidence:
    """Collect evidence from one text stream without retaining output or raw usage."""
    for item in iter_chat_text_stream(chunks, profile, expected_model=expected_model, max_frame_bytes=max_frame_bytes):
        if isinstance(item, ChatStreamEvidence):
            return item
    raise RuntimeError("Chat stream did not produce terminal evidence")


def iter_chat_text_stream(
    chunks: Iterable[bytes], profile: ChatTextUsageProfile, *,
    expected_model: str, max_frame_bytes: int = 1_048_576, max_stream_bytes: int = 4_194_304,
) -> Iterator[ChatTextDelta | ChatStreamEvidence]:
    """Yield validated text deltas followed by local terminal evidence."""
    if not expected_model or type(max_frame_bytes) is not int or max_frame_bytes < 1:
        raise ValueError("A stream requires an exact model ID and positive frame bound")
    if type(max_stream_bytes) is not int or max_stream_bytes < 1:
        raise ValueError("A stream requires a positive total byte bound")
    response_id = None
    finish_reason = None
    usage = None
    stream_issue = StreamIssue.TRUNCATED
    try:
        for data in _sse_data(chunks, max_frame_bytes, max_stream_bytes):
            if data == b"[DONE]":
                if finish_reason is not None:
                    stream_issue = None
                break
            try:
                event = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object,
                                   parse_constant=_reject_constant)
            except (RecursionError, ValueError):
                raise _StreamFailure(StreamIssue.INVALID_EVENT) from None
            if not isinstance(event, dict):
                raise _StreamFailure(StreamIssue.INVALID_EVENT)
            if "error" in event:
                raise _StreamFailure(StreamIssue.UPSTREAM_ERROR)

            incoming_id = event.get("id")
            if (
                not isinstance(incoming_id, str) or not incoming_id or event.get("model") != expected_model
                or (response_id is not None and incoming_id != response_id)
            ):
                raise _StreamFailure(StreamIssue.IDENTITY_MISMATCH)
            response_id = incoming_id
            choices = event.get("choices")
            if not isinstance(choices, list) or len(choices) > 1 or event.get("object") != "chat.completion.chunk":
                raise _StreamFailure(StreamIssue.INVALID_EVENT)
            incoming_usage = event.get("usage")
            if incoming_usage is not None:
                if choices or finish_reason is None or usage is not None:
                    raise _StreamFailure(StreamIssue.INVALID_EVENT)
                usage = incoming_usage
            elif choices:
                choice = choices[0]
                if (finish_reason is not None or not isinstance(choice, dict)
                        or type(choice.get("index")) is not int or choice["index"] != 0
                        or not _text_delta(choice.get("delta"))):
                    raise _StreamFailure(StreamIssue.INVALID_EVENT)
                reason = choice.get("finish_reason")
                if reason not in (None, "stop", "length", "content_filter"):
                    raise _StreamFailure(StreamIssue.INVALID_EVENT)
                finish_reason = reason
                delta = choice["delta"]
                values = (delta.get("role"), delta.get("content"), delta.get("refusal"))
                if any(value is not None for value in values):
                    yield ChatTextDelta(*values)
    except _StreamFailure as error:
        stream_issue = error.issue
    except OSError:
        stream_issue = StreamIssue.TRANSPORT_INTERRUPTED

    evidence = normalize_chat_text_usage(usage, profile, terminal_response_verified=stream_issue is None)
    yield ChatStreamEvidence(response_id, finish_reason, evidence, stream_issue)
