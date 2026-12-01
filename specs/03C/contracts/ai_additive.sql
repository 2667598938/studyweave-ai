-- Candidate only. No production migration executed. Cross-row invariants and authority in INTEGRATION.md.

CREATE TABLE `sw_chunk_bindings` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  chunk_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  chunk_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'Core external reference',
  parent_chunk_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
  chunk_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  context_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  kind ENUM('text','formula','code','table','group','parent') NOT NULL,
  token_count INT UNSIGNED NOT NULL,
  is_retrievable BOOLEAN NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (chunk_id) REFERENCES `retrieval_chunks`(id),
  FOREIGN KEY (parent_chunk_id) REFERENCES `retrieval_chunks`(id),
  UNIQUE KEY uq_sw_binding (chunk_id),
  UNIQUE KEY uq_sw_chunk_hash (chunk_set_id,chunk_hash),
  CHECK (token_count>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_chunk_spans` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  chunk_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  parse_block_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL COMMENT 'Core external reference',
  ordinal INT UNSIGNED NOT NULL,
  block_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  begin_cp INT UNSIGNED NULL,
  end_cp INT UNSIGNED NULL,
  locator JSON NOT NULL,
  role ENUM('TITLE','CONDITION','BODY','FORMULA','CODE','TABLE','CONTEXT') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (chunk_id) REFERENCES `retrieval_chunks`(id),
  UNIQUE KEY uq_sw_span (chunk_id,ordinal),
  CHECK ((begin_cp IS NULL AND end_cp IS NULL) OR (begin_cp IS NOT NULL AND end_cp IS NOT NULL AND end_cp>begin_cp))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_chunk_issues` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  chunk_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  parse_block_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  issue_code VARCHAR(80) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  severity ENUM('BLOCKING','REVIEW') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_sw_issue (chunk_set_id,parse_block_id,issue_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_embedding_batches` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  build_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  batch_no INT UNSIGNED NOT NULL,
  input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  profile_fingerprint CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  job_fence BIGINT UNSIGNED NOT NULL,
  input_count INT UNSIGNED NOT NULL,
  output_count INT UNSIGNED NULL,
  output_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
  output_object_ref VARCHAR(512) NULL,
  permit_ref VARCHAR(160) NULL,
  state ENUM('PENDING','RUNNING','DONE','FAILED','UNKNOWN') NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uq_sw_batch (build_id,batch_no),
  CHECK (state<>'DONE' OR (output_count IS NOT NULL AND output_count=input_count AND output_hash IS NOT NULL AND output_object_ref IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
