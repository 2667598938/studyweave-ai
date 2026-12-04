-- PLAN-01 / PLAN-04 candidate schema (C5 autonomous slice).
--
-- Scope: exam goal (including a caller-chosen exam year) and daily study tasks
-- with completion evidence. Nothing here schedules work automatically: the
-- product rules for generated plans are not frozen yet, so tasks are created
-- explicitly and the service refuses to invent them.
--
-- Goals and tasks are scoped by (environment, user_id); every query in
-- PlanService carries both, so one account can never read another's plan.

CREATE TABLE plan_goals (
  environment   VARCHAR(64)     NOT NULL,
  id            CHAR(26)        NOT NULL,
  user_id       BIGINT UNSIGNED NOT NULL,
  title         VARCHAR(120)    NOT NULL,
  exam_name     VARCHAR(120)    NOT NULL,
  exam_year     SMALLINT UNSIGNED NOT NULL,
  exam_date     DATE            NULL,
  target_score  DECIMAL(6,1)    NULL,
  weekly_hours  INT UNSIGNED    NOT NULL,
  status        VARCHAR(16)     NOT NULL,
  created_at    DATETIME(6)     NOT NULL,
  updated_at    DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, id),
  KEY idx_goal_user (environment, user_id, status),
  CONSTRAINT fk_goal_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id)
) ENGINE=InnoDB;

CREATE TABLE plan_tasks (
  environment    VARCHAR(64)     NOT NULL,
  id             CHAR(26)        NOT NULL,
  user_id        BIGINT UNSIGNED NOT NULL,
  goal_id        CHAR(26)        NOT NULL,
  subject        VARCHAR(32)     NOT NULL,
  title          VARCHAR(200)    NOT NULL,
  due_date       DATE            NOT NULL,
  planned_minutes INT UNSIGNED   NOT NULL,
  spent_seconds  INT UNSIGNED    NOT NULL DEFAULT 0,
  state          VARCHAR(16)     NOT NULL,
  completed_at   DATETIME(6)     NULL,
  created_at     DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, id),
  KEY idx_task_day (environment, user_id, due_date, state),
  KEY idx_task_goal (environment, goal_id),
  CONSTRAINT fk_task_user FOREIGN KEY (environment, user_id)
    REFERENCES a1_users (environment, id),
  CONSTRAINT fk_task_goal FOREIGN KEY (environment, goal_id)
    REFERENCES plan_goals (environment, id)
) ENGINE=InnoDB;

-- Idempotency for plan writes. A retried create (double click, flaky network)
-- returns the id it already produced instead of a second goal or task.
CREATE TABLE plan_receipts (
  environment VARCHAR(64)     NOT NULL,
  user_id     BIGINT UNSIGNED NOT NULL,
  request_key VARCHAR(128)    NOT NULL,
  command     VARCHAR(32)     NOT NULL,
  result_id   CHAR(26)        NOT NULL,
  created_at  DATETIME(6)     NOT NULL,
  PRIMARY KEY (environment, user_id, request_key)
) ENGINE=InnoDB;
