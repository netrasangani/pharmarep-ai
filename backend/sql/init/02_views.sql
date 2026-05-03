-- Optimized analytics views

CREATE OR REPLACE VIEW doctor_activity_60_days AS
SELECT
    d.id AS doctor_id,
    d.name,
    d.specialty,
    d.city,
    d.tier,
    COUNT(p.id) AS prescription_count_60d,
    COALESCE(SUM(p.quantity), 0)::BIGINT AS total_quantity_60d,
    MAX(p.date) AS last_prescription_date
FROM doctors d
LEFT JOIN prescriptions p
    ON p.doctor_id = d.id
    AND p.date >= (CURRENT_DATE - INTERVAL '60 days')
GROUP BY d.id, d.name, d.specialty, d.city, d.tier;

CREATE OR REPLACE VIEW territory_performance_summary AS
SELECT
    territory,
    SUM(revenue) AS total_revenue,
    AVG(revenue) AS avg_daily_revenue,
    COUNT(*)::BIGINT AS day_records,
    MIN(date) AS period_start,
    MAX(date) AS period_end
FROM territory_sales
WHERE date >= (CURRENT_DATE - INTERVAL '90 days')
GROUP BY territory;

CREATE OR REPLACE VIEW declining_prescribers AS
WITH bounds AS (
    SELECT
        CURRENT_DATE AS today,
        CURRENT_DATE - INTERVAL '30 days' AS recent_start,
        CURRENT_DATE - INTERVAL '60 days' AS prev_start,
        CURRENT_DATE - INTERVAL '30 days' AS prev_end
),
recent AS (
    SELECT p.doctor_id, COUNT(*)::BIGINT AS rx_count
    FROM prescriptions p, bounds b
    WHERE p.date >= b.recent_start
    GROUP BY p.doctor_id
),
previous AS (
    SELECT p.doctor_id, COUNT(*)::BIGINT AS rx_count
    FROM prescriptions p, bounds b
    WHERE p.date >= b.prev_start AND p.date < b.prev_end
    GROUP BY p.doctor_id
)
SELECT
    d.id AS doctor_id,
    d.name,
    d.specialty,
    d.city,
    d.tier,
    COALESCE(r.rx_count, 0) AS scripts_recent_30d,
    COALESCE(pr.rx_count, 0) AS scripts_prev_30d,
    COALESCE(r.rx_count, 0) - COALESCE(pr.rx_count, 0) AS script_delta,
    CASE
        WHEN COALESCE(pr.rx_count, 0) >= 3
            AND COALESCE(r.rx_count, 0) < (COALESCE(pr.rx_count, 0) * 0.85::numeric)
        THEN true
        WHEN COALESCE(pr.rx_count, 0) >= 5
            AND COALESCE(r.rx_count, 0) < (COALESCE(pr.rx_count, 0) * 0.92::numeric)
        THEN true
        ELSE false
    END AS is_declining
FROM doctors d
LEFT JOIN recent r ON r.doctor_id = d.id
LEFT JOIN previous pr ON pr.doctor_id = d.id
WHERE (
    COALESCE(pr.rx_count, 0) >= 3
    AND COALESCE(r.rx_count, 0) < (COALESCE(pr.rx_count, 0) * 0.85::numeric)
) OR (
    COALESCE(pr.rx_count, 0) >= 5
    AND COALESCE(r.rx_count, 0) < (COALESCE(pr.rx_count, 0) * 0.92::numeric)
);
