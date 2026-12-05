CREATE TABLE IF NOT EXISTS plan_reporting_preferences (
  environment VARCHAR(64) NOT NULL,
  user_id BIGINT UNSIGNED NOT NULL,
  timezone VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL,
  version BIGINT NOT NULL,
  updated_at DATETIME(6) NOT NULL,
  PRIMARY KEY (environment, user_id),
  CONSTRAINT fk_plan_reporting_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id),
  CONSTRAINT ck_plan_reporting_version CHECK (version >= 1)
) ENGINE=InnoDB;

SET @ddl = (SELECT IF(COUNT(*) = 0,
  'ALTER TABLE plan_tasks ADD INDEX idx_task_completion_time (environment, user_id, state, completed_at)', 'SELECT 1')
  FROM information_schema.statistics WHERE table_schema=DATABASE() AND table_name='plan_tasks'
    AND index_name='idx_task_completion_time');
PREPARE step FROM @ddl;
EXECUTE step;
DEALLOCATE PREPARE step;
