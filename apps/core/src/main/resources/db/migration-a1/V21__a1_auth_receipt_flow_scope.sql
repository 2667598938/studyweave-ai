CREATE TABLE IF NOT EXISTS a1_auth_flows (
  environment VARCHAR(64) NOT NULL,
  flow_digest CHAR(64) NOT NULL,
  expires_at DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, flow_digest),
  KEY idx_a1_auth_flow_expiry (environment, expires_at)
) ENGINE=InnoDB;

-- Historic unbound receipts stay stored but are never authorized by a key alone.
SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_auth_receipts ADD COLUMN auth_flow_digest CHAR(64) NULL', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_auth_receipts'
    AND column_name='auth_flow_digest');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_email_challenges ADD COLUMN auth_flow_digest CHAR(64) NULL', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_email_challenges'
    AND column_name='auth_flow_digest');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_auth_proofs ADD COLUMN auth_flow_digest CHAR(64) NULL', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_auth_proofs'
    AND column_name='auth_flow_digest');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE a1_auth_replacement_intents ADD COLUMN auth_flow_digest CHAR(64) NULL', 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='a1_auth_replacement_intents'
    AND column_name='auth_flow_digest');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;
