-- Initial demonstration investigations

INSERT INTO investigations (id, title, description, category, priority, status, assigned_investigator, created_at, updated_at)
VALUES 
('CASE-2026-003', 'Suspicious Account Activity & Brute Force', 'Review repeated authentication failures originating from an anomalous IP range.', 'Account activity', 'High', 'Under investigation', 'Specialist Vance', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
('CASE-2026-002', 'Targeted Executive Phishing Email', 'Header and credential-harvesting link inspection from a spear-phishing lure.', 'Phishing', 'Medium', 'Evidence review', 'Specialist Chen', CURRENT_TIMESTAMP - INTERVAL '1 DAY', CURRENT_TIMESTAMP),
('CASE-2026-001', 'Baseline Web Access Log Audit', 'Baseline audit of external API gateway access logs for SQL injection signatures.', 'Digital forensics', 'Low', 'Resolved', 'Lead Investigator', CURRENT_TIMESTAMP - INTERVAL '5 DAY', CURRENT_TIMESTAMP)
ON CONFLICT (id) DO NOTHING;

INSERT INTO evidence (id, investigation_id, file_name, file_type, file_size_bytes, sha256_hash, storage_path, uploaded_by, verification_status)
VALUES
('EVD-2026-001', 'CASE-2026-003', 'auth_audit.log', 'Log', 14200, '3e4f8a1290bc56ef34781290abcd5678ef1234567890abcdef1234567890abcd', 'storage/evidence/auth_audit.log', 'Specialist Vance', 'VERIFIED'),
('EVD-2026-002', 'CASE-2026-002', 'urgent_invoice.eml', 'Email', 8540, 'a1b2c3d4e5f60718293a4b5c6d7e8f901234567890abcdef1234567890abcdef', 'storage/evidence/urgent_invoice.eml', 'Specialist Chen', 'VERIFIED')
ON CONFLICT (id) DO NOTHING;
