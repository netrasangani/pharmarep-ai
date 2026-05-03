-- Demo seed: ~50 doctors, prescriptions, visits, territory sales
TRUNCATE territory_sales, visits, prescriptions, doctors RESTART IDENTITY CASCADE;

INSERT INTO doctors (name, specialty, city, tier) VALUES
('Dr. Sarah Chen', 'Cardiology', 'Boston', 'tier_1'),
('Dr. James Okonkwo', 'Cardiology', 'Boston', 'tier_1'),
('Dr. Emily Roberts', 'Endocrinology', 'Boston', 'tier_2'),
('Dr. Michael Torres', 'Primary Care', 'Boston', 'tier_2'),
('Dr. Priya Patel', 'Neurology', 'Chicago', 'tier_1'),
('Dr. David Kim', 'Oncology', 'Chicago', 'tier_1'),
('Dr. Linda Martinez', 'Primary Care', 'Chicago', 'tier_2'),
('Dr. Robert Singh', 'Rheumatology', 'Chicago', 'tier_2'),
('Dr. Anna Volkov', 'Cardiology', 'Seattle', 'tier_1'),
('Dr. Chris Nguyen', 'Endocrinology', 'Seattle', 'tier_2'),
('Dr. Olivia Brown', 'Primary Care', 'Seattle', 'tier_2'),
('Dr. Henry Walsh', 'Pulmonology', 'Seattle', 'tier_3'),
('Dr. Maria Gonzalez', 'Oncology', 'Dallas', 'tier_1'),
('Dr. Steven Lee', 'Cardiology', 'Dallas', 'tier_2'),
('Dr. Rachel Adams', 'Primary Care', 'Dallas', 'tier_2'),
('Dr. Kevin O''Brien', 'Gastroenterology', 'Dallas', 'tier_3'),
('Dr. Fatima Al-Hassan', 'Endocrinology', 'Atlanta', 'tier_1'),
('Dr. Brian Cole', 'Neurology', 'Atlanta', 'tier_2'),
('Dr. Jessica Moore', 'Primary Care', 'Atlanta', 'tier_2'),
('Dr. Amir Rahman', 'Cardiology', 'Atlanta', 'tier_1'),
('Dr. Susan Park', 'Rheumatology', 'Boston', 'tier_3'),
('Dr. Daniel Foster', 'Oncology', 'Boston', 'tier_2'),
('Dr. Karen White', 'Primary Care', 'Chicago', 'tier_3'),
('Dr. Greg Phillips', 'Pulmonology', 'Chicago', 'tier_3'),
('Dr. Nina Kapoor', 'Endocrinology', 'Seattle', 'tier_1'),
('Dr. Tom Bradley', 'Cardiology', 'Seattle', 'tier_2'),
('Dr. Yuki Tanaka', 'Neurology', 'Dallas', 'tier_2'),
('Dr. Angela Scott', 'Primary Care', 'Dallas', 'tier_1'),
('Dr. Victor Mensah', 'Oncology', 'Atlanta', 'tier_2'),
('Dr. Laura Jensen', 'Gastroenterology', 'Boston', 'tier_3'),
('Dr. Mark Ellis', 'Primary Care', 'Boston', 'tier_2'),
('Dr. Sofia Ricci', 'Cardiology', 'Chicago', 'tier_2'),
('Dr. Paul Henderson', 'Endocrinology', 'Chicago', 'tier_3'),
('Dr. Diane Clark', 'Neurology', 'Seattle', 'tier_3'),
('Dr. Eric Vaughn', 'Rheumatology', 'Seattle', 'tier_2'),
('Dr. Monica Reyes', 'Primary Care', 'Dallas', 'tier_3'),
('Dr. John Patterson', 'Cardiology', 'Dallas', 'tier_1'),
('Dr. Helen Zhou', 'Oncology', 'Atlanta', 'tier_1'),
('Dr. Frank Murphy', 'Pulmonology', 'Atlanta', 'tier_3'),
('Dr. Grace Okafor', 'Endocrinology', 'Boston', 'tier_2'),
('Dr. Ray Sullivan', 'Primary Care', 'Chicago', 'tier_1'),
('Dr. Bethany King', 'Cardiology', 'Chicago', 'tier_3'),
('Dr. Omar Farouk', 'Neurology', 'Boston', 'tier_2'),
('Dr. Jill Carter', 'Oncology', 'Seattle', 'tier_2'),
('Dr. Wes Jordan', 'Primary Care', 'Seattle', 'tier_1'),
('Dr. Camille Dubois', 'Rheumatology', 'Dallas', 'tier_2'),
('Dr. Ian McCarthy', 'Gastroenterology', 'Dallas', 'tier_3'),
('Dr. Rose Kim', 'Cardiology', 'Atlanta', 'tier_2'),
('Dr. Nate Brooks', 'Endocrinology', 'Atlanta', 'tier_3'),
('Dr. Vivian Shaw', 'Primary Care', 'Boston', 'tier_1'),
('Dr. Leo Fernandez', 'Pulmonology', 'Chicago', 'tier_2');

-- Prescriptions (bulk-ish): last 120 days
INSERT INTO prescriptions (doctor_id, drug_name, date, quantity)
SELECT
    1 + floor(random() * 50)::int AS doctor_id,
    (ARRAY['Lipitor', 'Metformin', 'Humira', 'Keytruda', 'Eliquis', 'Ozempic', 'Trulicity', 'Januvia'])[1 + floor(random() * 8)::int],
    CURRENT_DATE - (floor(random() * 120))::int,
    1 + floor(random() * 40)::int
FROM generate_series(1, 520);

-- Ensure FK validity (doctor_id 1..50)
UPDATE prescriptions SET doctor_id = ((doctor_id - 1) % 50) + 1;

INSERT INTO visits (rep_id, doctor_id, visit_date)
SELECT
    'REP-' || lpad((1 + floor(random() * 12)::int)::text, 3, '0'),
    1 + floor(random() * 50)::int,
    CURRENT_DATE - (floor(random() * 90))::int
FROM generate_series(1, 220);

UPDATE visits SET doctor_id = ((doctor_id - 1) % 50) + 1;

-- Territory sales: 5 territories, daily rows last 90 days
INSERT INTO territory_sales (territory, revenue, date)
SELECT t.territory,
       round((8000 + random() * 12000)::numeric, 2),
       d.day::date
FROM (
    SELECT unnest(ARRAY['Northeast', 'Midwest', 'Pacific', 'South Central', 'Southeast']) AS territory
) t
CROSS JOIN generate_series(
    CURRENT_DATE - 89,
    CURRENT_DATE,
    interval '1 day'
) AS d(day);

ANALYZE doctors;
ANALYZE prescriptions;
ANALYZE visits;
ANALYZE territory_sales;
