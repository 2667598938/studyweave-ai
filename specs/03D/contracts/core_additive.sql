-- Candidate DDL only. No migrations executed. Cross-row and cross-store checks in INTEGRATION.md.
CREATE TABLE `sw_retrieval_policy_versions` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  policy_key VARCHAR(80) NOT NULL,
  revision INT UNSIGNED NOT NULL,
  policy_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  config JSON NOT NULL,
  state ENUM('DRAFT','VERIFIED','BLOCKED') NOT NULL,
  UNIQUE KEY uq_ret_policy (policy_key,revision),
  UNIQUE KEY uq_ret_hash (policy_hash),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE `sw_retrieval_policy_heads` (
  id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL PRIMARY KEY,
  namespace_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  policy_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
  version BIGINT UNSIGNED NOT NULL DEFAULT 1,
  state ENUM('ACTIVE','BLOCKED') NOT NULL,
  FOREIGN KEY(namespace_id) REFERENCES sw_index_namespaces(id),
  FOREIGN KEY(policy_id) REFERENCES sw_retrieval_policy_versions(id),
  UNIQUE KEY uq_ret_head (namespace_id),
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

