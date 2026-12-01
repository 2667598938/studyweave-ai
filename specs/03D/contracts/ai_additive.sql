-- Candidate DDL only. No migrations executed. Cross-row and cross-store checks in INTEGRATION.md.
CREATE TABLE `sw_retrieval_runs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  principal_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  request_key VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  query_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  request_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  policy_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'Core external reference',
  snapshot_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'Core external reference',
  generation_set_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  plan_json JSON NOT NULL,
  state ENUM('CREATED','RUNNING','READY','EMPTY','DEGRADED','BLOCKED','FAILED','CANCELLED','EXPIRED') NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  deadline_at DATETIME(6) NOT NULL,
  UNIQUE KEY uq_ret_run (principal_ref,request_key),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_retrieval_route_receipts` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  route_key ENUM('BM25','DENSE','LEARNED_SPARSE','LEXHASH_TEST','FUSION','RERANK') NOT NULL,
  profile_fingerprint CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  generation_set_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  result_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  state ENUM('COMPLETE','EMPTY','TIMEOUT','FAILED','NOT_AVAILABLE','BLOCKED') NOT NULL,
  latency_us BIGINT UNSIGNED NULL,
  FOREIGN KEY(run_id) REFERENCES sw_retrieval_runs(id),
  UNIQUE KEY uq_ret_route (run_id,route_key),
  CHECK (state NOT IN ('COMPLETE','EMPTY') OR result_hash IS NOT NULL),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_retrieval_hits` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  receipt_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  chunk_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  chunk_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  rank_no INT UNSIGNED NOT NULL,
  score DOUBLE NOT NULL,
  FOREIGN KEY(receipt_id) REFERENCES sw_retrieval_route_receipts(id),
  FOREIGN KEY(chunk_id) REFERENCES retrieval_chunks(id),
  UNIQUE KEY uq_ret_hit (receipt_id,chunk_id),
  UNIQUE KEY uq_ret_rank (receipt_id,rank_no),
  CHECK (rank_no>0),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_retrieval_evidence_sets` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  receipt_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  snapshot_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  object_ref VARCHAR(512) NULL,
  state ENUM('CANDIDATE_ONLY','INSUFFICIENT','BLOCKED') NOT NULL,
  reason_code VARCHAR(80) NOT NULL,
  expires_at DATETIME(6) NOT NULL,
  FOREIGN KEY(run_id) REFERENCES sw_retrieval_runs(id),
  FOREIGN KEY(receipt_id) REFERENCES sw_retrieval_route_receipts(id),
  UNIQUE KEY uq_ret_evidence (run_id,manifest_hash),
  CHECK (state<>'CANDIDATE_ONLY' OR object_ref IS NOT NULL),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_retrieval_eval_runs` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  experiment_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL COMMENT '02E experiment external reference; null only sandbox',
  policy_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  corpus_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  qrels_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  config_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  report_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  report_ref VARCHAR(512) NULL,
  sandbox_only BOOLEAN NOT NULL,
  state ENUM('QUEUED','RUNNING','COMPLETE','FAILED','BLOCKED') NOT NULL,
  CHECK (sandbox_only OR experiment_ref IS NOT NULL),
  CHECK (state<>'COMPLETE' OR (report_hash IS NOT NULL AND report_ref IS NOT NULL)),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

