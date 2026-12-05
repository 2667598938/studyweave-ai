import unittest
from dataclasses import replace
from datetime import UTC, datetime

from studyweave_ai.discovery import (
    CandidateState, CatalogProjection, DiffKind, DiffStatus, DiscoveryScope,
    DiscoverySnapshot, SnapshotStatus, compare_catalog, parse_models_snapshot,
)


def model(model_id, **metadata):
    return {"id": model_id, "object": "model", **metadata}


class DiscoverySnapshotTest(unittest.TestCase):
    def setUp(self):
        self.scope = DiscoveryScope(
            environment="test", provider_id="provider-a", endpoint_profile_id="api-a",
            endpoint_revision="endpoint-r1", credential_scope_id="group-a", credential_revision="key-r7",
        )
        self.now = datetime(2026, 12, 5, tzinfo=UTC)

    def parse(self, *rows, sequence=2, complete=True, scope=None, **metadata):
        return parse_models_snapshot(
            scope or self.scope, sequence, self.now, f"evidence-{sequence}",
            {"object": "list", "data": list(rows), **metadata}, complete=complete,
        )

    def test_exact_ids_and_draft_only_additions(self):
        snapshot = self.parse(model("Model/X"), model("model/X"), model("模型:版本"))
        result = compare_catalog(snapshot, CatalogProjection(self.scope, 0))
        self.assertEqual(DiffStatus.READY, result.status)
        self.assertEqual(["Model/X", "model/X", "模型:版本"], [change.model_id for change in result.changes])
        for change in result.changes:
            self.assertEqual(DiffKind.ADDED, change.kind)
            self.assertEqual(CandidateState.DRAFT, change.proposed_state)
            self.assertIsNone(change.observed.reported_revision)
            self.assertIsNone(change.previous)

    def test_scope_checks_each_boundary_before_diffing(self):
        old = self.parse(model("same/upstream-model-id"), sequence=1)
        catalog = CatalogProjection(self.scope, 1, old.models)
        for field in (
            "environment", "provider_id", "endpoint_profile_id", "endpoint_revision",
            "credential_scope_id", "credential_revision",
        ):
            with self.subTest(field=field):
                new_scope = replace(self.scope, **{field: "another"})
                same_id = self.parse(model("same/upstream-model-id"), scope=new_scope)
                refused = compare_catalog(same_id, catalog)
                self.assertEqual(DiffStatus.SCOPE_MISMATCH, refused.status)
                self.assertEqual((), refused.changes)
                new_catalog = compare_catalog(same_id, CatalogProjection(new_scope, 0))
                self.assertEqual(DiffKind.ADDED, new_catalog.changes[0].kind)

    def test_complete_snapshot_yields_all_four_diff_kinds_without_updating_catalog(self):
        old = self.parse(model("deleted"), model("changed", revision="r1"), model("same"), sequence=1)
        catalog = CatalogProjection(self.scope, 1, old.models)
        new = self.parse(model("same"), model("added"), model("changed", revision="r2"))
        result = compare_catalog(new, catalog)
        self.assertEqual(1, result.expected_catalog_sequence)
        self.assertEqual(
            [("added", DiffKind.ADDED), ("changed", DiffKind.CHANGED),
             ("deleted", DiffKind.MISSING), ("same", DiffKind.UNCHANGED)],
            [(change.model_id, change.kind) for change in result.changes],
        )
        self.assertEqual("r1", result.changes[1].previous.reported_revision)
        self.assertEqual("r2", result.changes[1].observed.reported_revision)
        self.assertIsNone(result.changes[2].observed)
        self.assertIsNone(result.changes[2].proposed_state)
        self.assertEqual(old.models, catalog.models)

    def test_empty_partial_failed_or_invalid_cannot_suggest_missing(self):
        old = self.parse(model("previous"), sequence=1)
        catalog = CatalogProjection(self.scope, 1, old.models)
        failed = parse_models_snapshot(self.scope, 2, self.now, "timeout", None, complete=False)
        for snapshot, status in [
            (self.parse(), SnapshotStatus.EMPTY),
            (self.parse(model("other"), complete=False), SnapshotStatus.PARTIAL),
            (self.parse(model("other"), has_more=True), SnapshotStatus.PARTIAL),
            (self.parse(model("other"), model("other")), SnapshotStatus.INVALID),
            (self.parse(model("other"), {"id": "malformed"}), SnapshotStatus.INVALID),
            (failed, SnapshotStatus.FAILED),
        ]:
            with self.subTest(status=status):
                self.assertEqual(status, snapshot.status)
                result = compare_catalog(snapshot, catalog)
                self.assertEqual(DiffStatus.SNAPSHOT_NOT_COMPLETE, result.status)
                self.assertEqual((), result.changes)

    def test_old_and_replayed_sequences_are_ignored(self):
        catalog = CatalogProjection(self.scope, 3)
        for sequence in (1, 2, 3):
            replay = self.parse(model("other"), sequence=sequence)
            result = compare_catalog(replay, catalog)
            self.assertEqual(DiffStatus.STALE_OR_REPLAY, result.status)
            self.assertEqual((), result.changes)
        newest = self.parse(model("other"), sequence=4)
        self.assertEqual(DiffStatus.READY, compare_catalog(newest, catalog).status)

    def test_unknown_metadata_does_not_create_capability_evidence(self):
        row = model("example", capabilities={"code": True}, api_key="must-not-leave-parser")
        snapshot = self.parse(row)
        old = self.parse(model("example"), sequence=1)
        self.assertNotIn("must-not-leave-parser", repr(snapshot))
        result = compare_catalog(snapshot, CatalogProjection(self.scope, 1, old.models))
        self.assertEqual(DiffKind.UNCHANGED, result.changes[0].kind)

    def test_snapshot_and_catalog_reject_invalid_inputs(self):
        snapshot = self.parse(model("ok"))
        with self.assertRaises(ValueError):
            DiscoverySnapshot(self.scope, 1, self.now, "evidence", SnapshotStatus.COMPLETE)
        with self.assertRaises(ValueError):
            CatalogProjection(self.scope, 1, snapshot.models * 2)
        for row in (model("   "), model("x\ny"), model("x", revision=1), model("x", created=True)):
            with self.subTest(row=row):
                self.assertEqual(SnapshotStatus.INVALID, self.parse(row).status)
        with self.assertRaises(ValueError):
            self.parse(model("ok"), sequence=True)


if __name__ == "__main__":
    unittest.main()
