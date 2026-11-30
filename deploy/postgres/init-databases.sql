-- Initialize isolated databases and least-privilege roles for each microservice
-- on the shared ParadeDB instance (ADR-0002, PRODUCT NFR8).
--
-- SECURITY: Default passwords below are for local development / CI only.
-- Production EC2 deployments MUST override IDENTITY_DB_PASSWORD,
-- INTERVIEW_DB_PASSWORD, AI_DB_PASSWORD, and CV_DB_PASSWORD via .env
-- before first database initialization (and rotate credentials regularly).

\set identity_pw 'dev_identity_pw'
\getenv identity_pw IDENTITY_DB_PASSWORD

\set interview_pw 'dev_interview_pw'
\getenv interview_pw INTERVIEW_DB_PASSWORD

\set ai_pw 'dev_ai_pw'
\getenv ai_pw AI_DB_PASSWORD

\set cv_pw 'dev_cv_pw'
\getenv cv_pw CV_DB_PASSWORD

-- Create non-superuser per-service roles
CREATE ROLE identity_app  LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD :'identity_pw';
CREATE ROLE interview_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD :'interview_pw';
CREATE ROLE ai_app        LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD :'ai_pw';
CREATE ROLE cv_app        LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD :'cv_pw';

-- Create isolated databases owned by their respective service roles
CREATE DATABASE identity  OWNER identity_app;
CREATE DATABASE interview OWNER interview_app;
CREATE DATABASE ai        OWNER ai_app;
CREATE DATABASE cv        OWNER cv_app;

-- Revoke PUBLIC access so each role can only connect to its own database
REVOKE ALL ON DATABASE identity  FROM PUBLIC;
GRANT ALL PRIVILEGES ON DATABASE identity  TO identity_app;

REVOKE ALL ON DATABASE interview FROM PUBLIC;
GRANT ALL PRIVILEGES ON DATABASE interview TO interview_app;

REVOKE ALL ON DATABASE ai        FROM PUBLIC;
GRANT ALL PRIVILEGES ON DATABASE ai        TO ai_app;

REVOKE ALL ON DATABASE cv        FROM PUBLIC;
GRANT ALL PRIVILEGES ON DATABASE cv        TO cv_app;

-- Configure schemas and required extensions per database
\connect identity
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO identity_app;

\connect interview
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO interview_app;

\connect ai
CREATE EXTENSION IF NOT EXISTS pg_search;
CREATE EXTENSION IF NOT EXISTS vector;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO ai_app;

\connect cv
CREATE EXTENSION IF NOT EXISTS vector;
REVOKE ALL ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO cv_app;
