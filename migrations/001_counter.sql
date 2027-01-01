-- Backward compatible with the existing daily counter and old API builds.
BEGIN;
SELECT pg_advisory_xact_lock(597012);
CREATE TABLE IF NOT EXISTS public.requests_by_day(day date PRIMARY KEY, runs bigint NOT NULL);
\getenv counter_password APP_PASSWORD
SELECT format('CREATE ROLE counter LOGIN PASSWORD %L', :'counter_password')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'counter') \gexec
GRANT USAGE ON SCHEMA public TO counter;
GRANT SELECT, INSERT, UPDATE ON public.requests_by_day TO counter;
COMMIT;
