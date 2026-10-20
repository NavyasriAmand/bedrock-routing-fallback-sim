CREATE VIEW IF NOT EXISTS v_policy_outcomes AS
SELECT
    policy_name,
    COUNT(*) AS total_requests,
    SUM(CASE WHEN status = 'OK' THEN 1 ELSE 0 END) AS succeeded,
    SUM(CASE WHEN status = 'FAILED' THEN 1 ELSE 0 END) AS failed,
    ROUND(SUM(cost_usd), 4) AS total_cost_usd
FROM routing_events
GROUP BY policy_name;

CREATE VIEW IF NOT EXISTS v_endpoint_mix AS
SELECT
    policy_name,
    served_by,
    COUNT(*) AS request_count
FROM routing_events
GROUP BY policy_name, served_by;

CREATE VIEW IF NOT EXISTS v_slo_findings AS
SELECT code, policy_name, detail
FROM routing_findings;
