-- Candidate AI-side DDL; R2 verification_records and 03D evidence sets are reused.
CREATE TABLE sw_teaching_drafts (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 delivery_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'Core external id',
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 evidence_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision BIGINT UNSIGNED NOT NULL, draft_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 obligations_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 claim_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 snapshot_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state ENUM('DRAFT','FROZEN','CHECKING','CHECKED','FAILED','SUPERSEDED') NOT NULL,
 FOREIGN KEY(run_id) REFERENCES agent_runs(id), FOREIGN KEY(evidence_set_id) REFERENCES sw_retrieval_evidence_sets(id),
 UNIQUE(delivery_ref,revision)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_claims (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 draft_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 claim_key VARCHAR(100) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 claim_type VARCHAR(48) NOT NULL, obligation_keys JSON NOT NULL, payload JSON NOT NULL,
 claim_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 FOREIGN KEY(draft_id) REFERENCES sw_teaching_drafts(id), UNIQUE(draft_id,claim_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_claim_evidence (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 claim_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 chunk_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 chunk_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 parse_revision_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 locator_json JSON NOT NULL, locator_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 quote_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 atom_manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 FOREIGN KEY(claim_id) REFERENCES sw_teaching_claims(id), FOREIGN KEY(chunk_id) REFERENCES retrieval_chunks(id),
 UNIQUE(claim_id,chunk_id,locator_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_teaching_verification_bindings (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 claim_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 verification_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 check_key VARCHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 attempt_no INT UNSIGNED NOT NULL, verifier_fingerprint CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 result_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 verdict ENUM('PASS','FAIL','UNKNOWN','BLOCKED') NOT NULL,
 FOREIGN KEY(claim_id) REFERENCES sw_teaching_claims(id), FOREIGN KEY(verification_id) REFERENCES verification_records(id),
 UNIQUE(claim_id,check_key,attempt_no), UNIQUE(verification_id), CHECK(attempt_no>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
