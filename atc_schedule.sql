-- ===================================================================
-- ATC runway schedule (takeoffs and landings)
-- ===================================================================
-- Adds one table, one view and one stored procedure on top of create_database.sql.
-- Safe to re-run: it never deletes existing data.
--
--   PGOPTIONS="-c search_path=airport" psql -d airport -f atc_schedule.sql
--
-- Business rule: ATC may only schedule a takeoff or landing for an airplane whose
-- most recent airworthiness test (test_event, recorded by a technician) passed.
-- A test passes when its score is at least 70% of that FAA test's max_score.

-- Runway Slot Table: one scheduled takeoff or landing
CREATE TABLE IF NOT EXISTS runway_slot (
    slot_id SERIAL PRIMARY KEY,
    reg_number TEXT NOT NULL,
    operation TEXT NOT NULL CHECK (operation IN ('Takeoff', 'Landing')),
    runway TEXT NOT NULL,
    scheduled_time TIMESTAMP NOT NULL,
    atc_ssn CHAR(9) NOT NULL,
    UNIQUE (runway, scheduled_time),          -- one movement per runway per minute slot
    FOREIGN KEY (reg_number) REFERENCES airplane(reg_number) ON DELETE CASCADE,
    FOREIGN KEY (atc_ssn) REFERENCES atc(ssn) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_runway_slot_time ON runway_slot(scheduled_time);

-- Airworthiness View: each airplane's latest test and whether it passed.
-- Airplanes with no test at all get NULLs and cleared = false.
CREATE OR REPLACE VIEW airworthiness_status AS
SELECT a.reg_number,
       a.model_number,
       latest.test_number,
       latest.test_name,
       latest.date AS test_date,
       latest.score,
       latest.max_score,
       latest.technician_ssn,
       COALESCE(latest.score >= 0.7 * latest.max_score, FALSE) AS cleared
FROM airplane a
LEFT JOIN LATERAL (
    SELECT te.test_number, ft.name AS test_name, te.date, te.score,
           ft.max_score, te.ssn AS technician_ssn
    FROM test_event te
    JOIN faa_test ft ON ft.test_number = te.test_number
    WHERE te.reg_number = a.reg_number
    ORDER BY te.date DESC, te.test_number DESC
    LIMIT 1
) latest ON TRUE;

-- ===================================
-- Stored Procedure 4: Schedule (or reschedule) a Runway Slot
-- ===================================
-- Business rules: only an ATC employee can schedule, the airplane must exist, and its
-- latest airworthiness test must have passed. Pass p_slot_id = NULL to create a new
-- slot, or an existing slot_id to change it (the same checks apply).
DROP FUNCTION IF EXISTS schedule_runway_slot(INTEGER, CHAR, TEXT, TEXT, TEXT, TIMESTAMP);
CREATE OR REPLACE FUNCTION schedule_runway_slot(p_slot_id INTEGER, p_atc_ssn CHAR(9), p_reg_number TEXT, p_operation TEXT, p_runway TEXT, p_time TIMESTAMP)
RETURNS INTEGER AS $$
DECLARE
    v_status airworthiness_status%ROWTYPE;
    v_slot_id INTEGER;
BEGIN
    IF NOT EXISTS (SELECT 1 FROM atc x WHERE x.ssn = p_atc_ssn) THEN
        RAISE EXCEPTION 'Employee % is not an air traffic controller.', p_atc_ssn;
    END IF;

    SELECT * INTO v_status FROM airworthiness_status s WHERE s.reg_number = p_reg_number;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Airplane % does not exist.', p_reg_number;
    END IF;

    IF v_status.test_number IS NULL THEN
        RAISE EXCEPTION 'Airplane % has no airworthiness test on record, so it cannot be scheduled.', p_reg_number;
    END IF;

    IF NOT v_status.cleared THEN
        RAISE EXCEPTION 'Airplane % failed its latest airworthiness test (% scored %/% on %). It needs a passing test (70%%) before it can be scheduled.',
            p_reg_number, v_status.test_name, v_status.score, v_status.max_score, v_status.test_date;
    END IF;

    IF p_slot_id IS NULL THEN
        INSERT INTO runway_slot (reg_number, operation, runway, scheduled_time, atc_ssn)
        VALUES (p_reg_number, p_operation, p_runway, p_time, p_atc_ssn)
        RETURNING slot_id INTO v_slot_id;
    ELSE
        UPDATE runway_slot
        SET reg_number = p_reg_number, operation = p_operation, runway = p_runway,
            scheduled_time = p_time, atc_ssn = p_atc_ssn
        WHERE slot_id = p_slot_id
        RETURNING slot_id INTO v_slot_id;
        IF NOT FOUND THEN
            RAISE EXCEPTION 'Runway slot % does not exist.', p_slot_id;
        END IF;
    END IF;

    RETURN v_slot_id;
END;
$$ LANGUAGE plpgsql
SET search_path FROM CURRENT;  -- the web app's connection doesn't set search_path, so pin it to the airport schema
