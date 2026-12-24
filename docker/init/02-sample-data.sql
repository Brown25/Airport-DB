-- Sample data for trying the app in Docker (not part of the real schema).
-- Manager login: SSN 111111111 / password manager123
SET search_path = airport;

INSERT INTO employee (ssn, name, password, address, phone, salary) VALUES
  ('111111111', 'Alice Manager', encode(sha256('manager123'::bytea), 'hex'), '1 Main St', '555-0001', 90000),
  ('222222222', 'Tom Tech',      encode(sha256('tech123'::bytea),    'hex'), '2 Oak Ave', '555-0002', 60000);
INSERT INTO manager    (ssn) VALUES ('111111111');
INSERT INTO technician (ssn) VALUES ('222222222');

INSERT INTO airplane_model VALUES ('B737', 180, 41000);
INSERT INTO airplane       VALUES ('N12345', 'B737');
INSERT INTO faa_test       VALUES (1, 'Engine Inspection', 100);
