import json
import unittest

from studyweave_ai.chat_stream import StreamIssue, inspect_chat_text_stream
from studyweave_ai.chat_usage import CacheReadMode, ChatTextUsageProfile, UsageIssue, UsageStatus


class ChatStreamTest(unittest.TestCase):
    def setUp(self):
        self.profile = ChatTextUsageProfile("chat-text-r1", CacheReadMode.REQUIRED_COUNT, 2_000)
        self.request_id = "chat-1"
        self.model = "model-1"

    def frame(self, choices, **fields):
        event = {
            "id": self.request_id, "model": self.model, "object": "chat.completion.chunk", "choices": choices,
            **fields,
        }
        return b"data: " + json.dumps(event, ensure_ascii=False).encode() + b"\r\n\r\n"

    def inspect(self, chunks, **options):
        return inspect_chat_text_stream(chunks, self.profile, expected_model=self.model, **options)

    def frames(self):
        output = self.frame([{"delta": {"content": "中文 🎓"}, "index": 0, "finish_reason": None}])
        finish = self.frame([{"delta": {}, "index": 0, "finish_reason": "stop"}])
        usage = self.frame([], usage={
            "prompt_tokens": 4, "completion_tokens": 2, "total_tokens": 6,
            "prompt_tokens_details": {"cached_tokens": 2},
        })
        return output, finish, usage, b"data: [DONE]\r\n\r\n"

    def test_stream_handles_fragmented_utf8_and_mixed_sse_line_endings(self):
        output, finish, usage, done = self.frames()
        payload = b": keepalive\r\r" + output + finish.replace(b"\r\n", b"\n") + usage + done
        result = self.inspect(bytes([byte]) for byte in payload)
        self.assertIsNone(result.issue)
        self.assertEqual(self.request_id, result.response_id)
        self.assertEqual("stop", result.finish_reason)
        self.assertEqual(UsageStatus.KNOWN, result.usage.status)
        self.assertEqual(2, result.usage.counters.cached_input)

    def test_multiline_data_is_joined(self):
        output, finish, usage, done = self.frames()
        usage = usage.replace(b', "usage":', b',\ndata: "usage":', 1)
        self.assertEqual(UsageStatus.KNOWN, self.inspect([output, finish, usage, done]).usage.status)

    def test_eof_before_done_is_still_unknown_even_after_usage(self):
        output, finish, usage, done = self.frames()
        partial = self.inspect([output, finish, usage])
        self.assertEqual(StreamIssue.TRUNCATED, partial.issue)
        self.assertEqual(UsageIssue.INCOMPLETE_RESPONSE, partial.usage.issue)
        missing = self.inspect([output, finish, done])
        self.assertIsNone(missing.issue)
        self.assertEqual(UsageIssue.MISSING_USAGE, missing.usage.issue)

    def test_bad_identity_duplicate_usage_and_provider_error_are_rejected(self):
        output, finish, usage, done = self.frames()
        for chunks, issue in [
            ([output, self.frame([], model="other"), done], StreamIssue.IDENTITY_MISMATCH),
            ([output, finish, usage, usage, done], StreamIssue.INVALID_EVENT),
            ([output, b'data: {"error":{"message":"provider failure"}}\n\n'], StreamIssue.UPSTREAM_ERROR),
        ]:
            with self.subTest(issue=issue):
                result = self.inspect(chunks)
                self.assertEqual(issue, result.issue)
                self.assertEqual(UsageStatus.UNKNOWN, result.usage.status)

    def test_bounds_apply_to_fragmented_frames(self):
        result = self.inspect([b"data: ", b"x" * 32], max_frame_bytes=24)
        self.assertEqual(StreamIssue.FRAME_TOO_LARGE, result.issue)
        self.assertEqual(UsageStatus.UNKNOWN, result.usage.status)

    def test_transport_failure_and_noncanonical_json_do_not_produce_accounting_evidence(self):
        output, finish, usage, _ = self.frames()

        def interrupted():
            yield from (output, finish, usage)
            raise TimeoutError()

        result = self.inspect(interrupted())
        self.assertEqual(StreamIssue.TRANSPORT_INTERRUPTED, result.issue)
        self.assertEqual(UsageIssue.INCOMPLETE_RESPONSE, result.usage.issue)
        for payload in (b'data: {"id": "a", "id": "b"}\n\n', b'data: {"usage": NaN}\n\n'):
            self.assertEqual(StreamIssue.INVALID_EVENT, self.inspect([payload]).issue)

    def test_only_supported_text_choices_accept_terminal_usage(self):
        _, _, usage, done = self.frames()
        for reason in ("stop", "length", "content_filter"):
            finish = self.frame([{"delta": {}, "index": 0, "finish_reason": reason}])
            self.assertEqual(UsageStatus.KNOWN, self.inspect([finish, usage, done]).usage.status)
        for delta, reason in [
            ({}, "made-up"), ([], "stop"), ({"tool_calls": [{"id": "call"}]}, "stop"),
            ({}, "tool_calls"), ({"content": ["unexpected"]}, "stop"),
        ]:
            with self.subTest(delta=delta, reason=reason):
                finish = self.frame([{"delta": delta, "index": 0, "finish_reason": reason}])
                evidence = self.inspect([finish, usage, done])
                self.assertEqual(StreamIssue.INVALID_EVENT, evidence.issue)
                self.assertEqual(UsageStatus.UNKNOWN, evidence.usage.status)


if __name__ == "__main__":
    unittest.main()
