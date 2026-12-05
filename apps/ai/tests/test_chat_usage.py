import unittest
from dataclasses import replace

from studyweave_ai.chat_usage import (
    CacheReadMode, ChatTextCounters, ChatTextUsageProfile, UsageIssue, UsageStatus,
    normalize_chat_text_usage,
)


class ChatUsageTest(unittest.TestCase):
    def setUp(self):
        self.profile = ChatTextUsageProfile("chat-text-v1", CacheReadMode.REQUIRED_COUNT, 10_000)
        self.raw = {
            "prompt_tokens": 100,
            "completion_tokens": 50,
            "total_tokens": 150,
            "prompt_tokens_details": {"cached_tokens": 20, "audio_tokens": 0},
            "completion_tokens_details": {"reasoning_tokens": 15, "audio_tokens": 0},
        }

    def usage(self, raw, *, profile=None, terminal=True):
        return normalize_chat_text_usage(raw, profile or self.profile, terminal_response_verified=terminal)

    def test_outputs_nonoverlapping_counters_and_preserves_included_reasoning(self):
        evidence = self.usage(self.raw)
        self.assertEqual(UsageStatus.KNOWN, evidence.status)
        self.assertEqual(ChatTextCounters(80, 20, 50, 15), evidence.counters)
        self.assertEqual("chat-text-v1", evidence.normalizer_revision)

    def test_explicit_zero_is_distinct_from_unknown_and_not_applicable(self):
        raw = dict(self.raw, prompt_tokens_details={"cached_tokens": 0})
        self.assertEqual(0, self.usage(raw).counters.cached_input)
        raw = dict(self.raw, prompt_tokens_details=None)
        self.assertEqual(UsageIssue.UNKNOWN_CACHE, self.usage(raw).issue)
        no_cache = replace(self.profile, cache_read_mode=CacheReadMode.NOT_APPLICABLE)
        self.assertEqual(ChatTextCounters(100, None, 50, 15), self.usage(raw, profile=no_cache).counters)
        self.assertEqual(UsageIssue.UNSUPPORTED_DIMENSION, self.usage(self.raw, profile=no_cache).issue)

    def test_missing_or_interrupted_response_never_generates_settlement_counters(self):
        for evidence, issue in [
            (self.usage(None), UsageIssue.MISSING_USAGE),
            (self.usage(self.raw, terminal=False), UsageIssue.INCOMPLETE_RESPONSE),
        ]:
            self.assertEqual(UsageStatus.UNKNOWN, evidence.status)
            self.assertEqual(issue, evidence.issue)
            self.assertIsNone(evidence.counters)

    def test_malformed_and_excessive_provider_values_fail_closed(self):
        for value in (-1, True, "100", 1.5, float("inf"), 10_001):
            with self.subTest(value=value):
                self.assertEqual(UsageIssue.INVALID_COUNTER,
                                 self.usage(dict(self.raw, prompt_tokens=value)).issue)
        cached = dict(self.raw, prompt_tokens_details={"cached_tokens": 101})
        reasoning = dict(self.raw, completion_tokens_details={"reasoning_tokens": 51})
        self.assertEqual(UsageIssue.INVALID_COUNTER, self.usage(cached).issue)
        self.assertEqual(UsageIssue.INVALID_COUNTER, self.usage(reasoning).issue)
        self.assertEqual(UsageIssue.INCONSISTENT_TOTAL,
                         self.usage(dict(self.raw, total_tokens=151)).issue)

    def test_extra_billable_dimensions_require_a_different_profile(self):
        for raw in (
            dict(self.raw, cache_write_tokens=5),
            dict(self.raw, prompt_tokens_details={"cached_tokens": 20, "audio_tokens": 4}),
            dict(self.raw, completion_tokens_details={"accepted_prediction_tokens": 1}),
        ):
            self.assertEqual(UsageIssue.UNSUPPORTED_DIMENSION, self.usage(raw).issue)
            self.assertIsNone(self.usage(raw).counters)


if __name__ == "__main__":
    unittest.main()
