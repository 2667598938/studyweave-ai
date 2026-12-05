-- Existing receipts represented committed operations. New task completion
-- intents reserve the original key before execution, without claiming the
-- unique completed resource until the business transaction commits.
SET @ddl = (SELECT IF(COUNT(*) = 0, CONCAT(
  'ALTER TABLE plan_receipts ADD COLUMN operation_state VARCHAR(12) NOT NULL DEFAULT ''COMMITTED'', ',
  'ADD COLUMN rejection_code VARCHAR(64) NULL, ADD COLUMN rejection_http_status SMALLINT NULL, ',
  'ADD CONSTRAINT ck_plan_receipt_outcome CHECK (',
  '(operation_state = ''COMMITTED'' AND rejection_code IS NULL AND rejection_http_status IS NULL) OR ',
  '(operation_state = ''UNKNOWN'' AND command = ''task.complete'' AND resource_id IS NULL ',
  'AND request_hash IS NOT NULL AND rejection_code IS NULL AND rejection_http_status IS NULL) OR ',
  '(operation_state = ''REJECTED'' AND command = ''task.complete'' AND resource_id IS NULL ',
  'AND request_hash IS NOT NULL AND rejection_code IS NOT NULL AND rejection_http_status IS NOT NULL ',
  'AND rejection_http_status BETWEEN 400 AND 499))'), 'SELECT 1')
  FROM information_schema.columns WHERE table_schema=DATABASE() AND table_name='plan_receipts'
    AND column_name='operation_state');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;
