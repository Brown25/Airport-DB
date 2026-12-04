-- Sample data for the ATC runway schedule page (optional, for trying it out).
-- Safe to re-run: existing rows are left alone.
--
--   PGOPTIONS="-c search_path=airport" psql -d airport -f atc_sample_data.sql
--
-- ATC login: 333333333 / atc123

INSERT INTO employee (ssn, name, password, address, phone, salary) VALUES
  ('222222222', 'Tom Tech',   encode(sha256('tech123'::bytea), 'hex'), '2 Oak Ave',  '555-0002', 60000),
  ('333333333', 'Ava Tower',  encode(sha256('atc123'::bytea),  'hex'), '3 Pine Rd',  '555-0003', 75000)
ON CONFLICT (ssn) DO NOTHING;
INSERT INTO technician (ssn) VALUES ('222222222') ON CONFLICT DO NOTHING;
INSERT INTO atc        (ssn) VALUES ('333333333') ON CONFLICT DO NOTHING;

INSERT INTO airplane_model VALUES ('B737', 180, 41000), ('A320', 150, 42000)
ON CONFLICT DO NOTHING;
INSERT INTO airplane VALUES ('N12345', 'B737'), ('N67890', 'A320'), ('N24680', 'B737')
ON CONFLICT DO NOTHING;
INSERT INTO faa_test VALUES (1, 'Engine Inspection', 100), (2, 'Landing Gear Check', 50)
ON CONFLICT DO NOTHING;

-- N12345 passed (92/100), N67890 failed its latest test (20/50), N24680 has no test yet.
INSERT INTO test_event (test_number, ssn, reg_number, date, duration, score) VALUES
  (1, '222222222', 'N12345', CURRENT_DATE - 2, '01:30:00', 92),
  (1, '222222222', 'N67890', CURRENT_DATE - 9, '01:10:00', 88),
  (2, '222222222', 'N67890', CURRENT_DATE - 1, '00:45:00', 20)
ON CONFLICT DO NOTHING;

INSERT INTO runway_slot (reg_number, operation, runway, scheduled_time, atc_ssn)
SELECT 'N12345', 'Takeoff', '09L', date_trunc('hour', now()::timestamp) + interval '2 hours', '333333333'
WHERE NOT EXISTS (SELECT 1 FROM runway_slot);
