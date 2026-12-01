-- Candidate MySQL 8 DDL; apply only after R2, 03A and owner approvals migration; no production execution.
CREATE TABLE sw_graph_alias_revisions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 knowledge_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 label VARCHAR(255) NOT NULL, normalized_label VARCHAR(255) NOT NULL, language VARCHAR(16) NOT NULL,
 revision INT UNSIGNED NOT NULL, review_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(16) NOT NULL CHECK(state IN ('DRAFT','APPROVED','REJECTED','WITHDRAWN')),
 UNIQUE(knowledge_version_id,language,normalized_label,revision),
 FOREIGN KEY(knowledge_version_id) REFERENCES knowledge_versions(id), FOREIGN KEY(review_id) REFERENCES review_records(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_edge_revisions (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 edge_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 from_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 to_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 scope_release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 profile_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision INT UNSIGNED NOT NULL, rationale TEXT NOT NULL, conditions JSON NOT NULL,
 content_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 review_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 state VARCHAR(16) NOT NULL CHECK(state IN ('DRAFT','APPROVED','REJECTED','WITHDRAWN')),
 UNIQUE(edge_id,scope_release_id,profile_hash,revision),
 FOREIGN KEY(edge_id) REFERENCES knowledge_edges(id), FOREIGN KEY(from_version_id) REFERENCES knowledge_versions(id),
 FOREIGN KEY(to_version_id) REFERENCES knowledge_versions(id), FOREIGN KEY(scope_release_id) REFERENCES kg_syllabus_releases(id), FOREIGN KEY(review_id) REFERENCES review_records(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_edge_evidence (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 edge_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 snapshot_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 source_epoch BIGINT UNSIGNED NOT NULL, locator JSON NOT NULL,
 evidence_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 UNIQUE(edge_revision_id,evidence_hash),
 FOREIGN KEY(edge_revision_id) REFERENCES sw_graph_edge_revisions(id), FOREIGN KEY(snapshot_id) REFERENCES kg_source_snapshots(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_releases (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 scope_release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 profile_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 revision INT UNSIGNED NOT NULL, manifest_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 change_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 state VARCHAR(16) NOT NULL CHECK(state IN ('DRAFT','VALIDATED','REVIEW','APPROVED','ACTIVE','RETIRED','BLOCKED','REJECTED')),
 UNIQUE(scope_release_id,profile_hash,revision),
 FOREIGN KEY(scope_release_id) REFERENCES kg_syllabus_releases(id), FOREIGN KEY(change_id) REFERENCES owner_change_requests(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_release_members (
 release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 edge_revision_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 PRIMARY KEY(release_id,edge_revision_id),
 FOREIGN KEY(release_id) REFERENCES sw_graph_releases(id), FOREIGN KEY(edge_revision_id) REFERENCES sw_graph_edge_revisions(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_heads (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 scope_release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 profile_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 release_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NULL,
 epoch BIGINT UNSIGNED NOT NULL, version BIGINT UNSIGNED NOT NULL,
 state VARCHAR(16) NOT NULL CHECK(state IN ('ACTIVE','BLOCKED','EMPTY')),
 UNIQUE(scope_release_id,profile_hash),
 FOREIGN KEY(scope_release_id) REFERENCES kg_syllabus_releases(id), FOREIGN KEY(release_id) REFERENCES sw_graph_releases(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE sw_graph_chunk_links (
 id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin PRIMARY KEY,
 knowledge_version_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 chunk_set_id CHAR(26) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 chunk_ref VARCHAR(128) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 chunk_hash CHAR(64) CHARACTER SET ascii COLLATE ascii_bin NOT NULL,
 state VARCHAR(16) NOT NULL CHECK(state IN ('CANDIDATE','APPROVED','WITHDRAWN')),
 UNIQUE(knowledge_version_id,chunk_set_id,chunk_ref),
 FOREIGN KEY(knowledge_version_id) REFERENCES knowledge_versions(id), FOREIGN KEY(chunk_set_id) REFERENCES sw_chunk_sets(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
-- Cross-row constraints in Core: version belongs to edge endpoint, scope/profile matches release/head, immutable manifest incl nodes/aliases, approvals match hash, evidence active, DAG validated at CAS.
-- Candidate edge-draft persistence, alias/node membership manifests, bridge profiles, epoch revocation events, and full CRUD require follow-up before migration. No fake source_id or active state.
