-- MySQL 8 candidate DDL. Apply only to disposable DB after validated R2/01/02A-D migrations.
-- Cross-row invariants, state transitions and immutability require domain transactions.
CREATE TABLE eval_dataset_versions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 dataset_key VARCHAR(128) NOT NULL,
 revision BIGINT UNSIGNED NOT NULL,
 state VARCHAR(16) NOT NULL,
 manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NULL,
 manifest_ref VARCHAR(512) NULL,
 frozen_at DATETIME(6) NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_dataset_revision(dataset_key,revision),
 CHECK (state IN ('DRAFT','REVIEWING','FROZEN','WITHDRAWN')),
 CHECK (state <> 'FROZEN' OR (manifest_hash IS NOT NULL AND frozen_at IS NOT NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_family_splits (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 family_key CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 split VARCHAR(8) NOT NULL,
 review_ref VARCHAR(128) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_family_split(family_key),
 CHECK (split IN ('TRAIN','DEV','TEST'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_cases (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 dataset_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 family_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 case_key VARCHAR(128) NOT NULL,
 exam_type VARCHAR(16) NOT NULL,
 scope_key VARCHAR(128) NOT NULL,
 difficulty VARCHAR(16) NOT NULL,
 source_ref VARCHAR(512) NOT NULL,
 rights_ref VARCHAR(128) NOT NULL,
 syllabus_ref VARCHAR(128) NOT NULL,
 valid_as_of DATE NOT NULL,
 input_ref VARCHAR(512) NOT NULL,
 input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 gold_ref VARCHAR(512) NOT NULL,
 rubric_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 required_checks JSON NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (dataset_id) REFERENCES eval_dataset_versions(id),
 FOREIGN KEY (family_id) REFERENCES eval_family_splits(id),
 UNIQUE KEY uq_dataset_case(dataset_id,case_key),
 KEY ix_case_scope(dataset_id,scope_key),
 CHECK (exam_type IN ('CS408','MATH1','MATH2','ENG1','ENG2','CONTROL','POLITICS','SYSTEM'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_case_reviews (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 case_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 reviewer_ref CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 round_no INT UNSIGNED NOT NULL,
 kind VARCHAR(16) NOT NULL,
 decision VARCHAR(16) NOT NULL,
 label_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 evidence_ref VARCHAR(512) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (case_id) REFERENCES eval_cases(id),
 UNIQUE KEY uq_case_review(case_id,reviewer_ref,round_no),
 CHECK (kind IN ('BLIND','ADJUDICATION')),
 CHECK (decision IN ('APPROVE','REJECT','UNKNOWN'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_run_manifests (
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 dataset_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 experiment_key VARCHAR(128) NOT NULL,
 arm VARCHAR(16) NOT NULL,
 plan_ref VARCHAR(512) NOT NULL,
 bundle_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 policy_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 execution_mode VARCHAR(24) NOT NULL,
 planned_count INT UNSIGNED NOT NULL,
 calculator_commit VARCHAR(64) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (run_id) REFERENCES eval_runs(id),
 FOREIGN KEY (dataset_id) REFERENCES eval_dataset_versions(id),
 CHECK (execution_mode IN ('LOCAL_FIXTURE','EXTERNAL')),
 CHECK (planned_count>0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_case_plan (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 case_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 sample_key VARCHAR(128) NOT NULL,
 arm VARCHAR(16) NOT NULL,
 repetition INT UNSIGNED NOT NULL,
 is_primary BOOLEAN NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (run_id) REFERENCES eval_runs(id),
 FOREIGN KEY (case_id) REFERENCES eval_cases(id),
 UNIQUE KEY uq_plan_sample(run_id,sample_key),
 UNIQUE KEY uq_plan_case(run_id,case_id,arm,repetition)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_case_scores (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 result_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 plan_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 dimension VARCHAR(32) NOT NULL,
 validator_version VARCHAR(128) NOT NULL,
 status VARCHAR(20) NOT NULL,
 input_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 evidence_ref VARCHAR(512) NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (result_id) REFERENCES eval_results(id),
 FOREIGN KEY (plan_id) REFERENCES eval_case_plan(id),
 UNIQUE KEY uq_score_dimension(result_id,dimension,validator_version),
 CHECK (status IN ('PASS','FAIL','UNKNOWN','NOT_APPLICABLE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_metric_reports (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 run_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 report_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 artifact_ref VARCHAR(512) NOT NULL,
 calculator_commit VARCHAR(64) NOT NULL,
 planned_count INT UNSIGNED NOT NULL,
 summary JSON NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 FOREIGN KEY (run_id) REFERENCES eval_runs(id),
 UNIQUE KEY uq_eval_report(run_id,report_hash)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
CREATE TABLE eval_monitor_windows (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
 model_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 bundle_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 scope_key VARCHAR(128) NOT NULL,
 window_start DATETIME(6) NOT NULL,
 window_end DATETIME(6) NOT NULL,
 sample_count BIGINT UNSIGNED NOT NULL,
 summary JSON NOT NULL,
 data_complete BOOLEAN NOT NULL,
 created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
 UNIQUE KEY uq_monitor_window(model_id,bundle_hash,scope_key,window_start,window_end),
 CHECK (window_end>window_start)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
