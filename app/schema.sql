CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS clients (id serial PRIMARY KEY, name text UNIQUE NOT NULL);

CREATE TABLE IF NOT EXISTS users (
    login text PRIMARY KEY, password_hash text NOT NULL, role text NOT NULL,
    client_id int REFERENCES clients, driver_name text);

CREATE TABLE IF NOT EXISTS contracts (number text PRIMARY KEY, client_id int NOT NULL REFERENCES clients);

CREATE TABLE IF NOT EXISTS penalty_rules (
    contract text NOT NULL REFERENCES contracts, version int NOT NULL, active boolean NOT NULL,
    clause text NOT NULL, min_delay_hours numeric NOT NULL, percent numeric NOT NULL);

CREATE TABLE IF NOT EXISTS trips (
    number text PRIMARY KEY, client_id int NOT NULL REFERENCES clients,
    contract text NOT NULL REFERENCES contracts, driver_login text NOT NULL,
    origin text NOT NULL, destination text NOT NULL, planned_at timestamp NOT NULL,
    delay_hours numeric NOT NULL DEFAULT 0, price_uah int NOT NULL, status text NOT NULL,
    contact_phone text NOT NULL, version int NOT NULL DEFAULT 1, rescheduled_to timestamp);

CREATE TABLE IF NOT EXISTS chunks (
    id serial PRIMARY KEY, contract text NOT NULL, client_id int NOT NULL, version int NOT NULL,
    clause text NOT NULL, body text NOT NULL, active boolean NOT NULL, embedding vector(1024) NOT NULL);

CREATE TABLE IF NOT EXISTS messages (
    id serial PRIMARY KEY, session_id text NOT NULL, login text NOT NULL,
    role text NOT NULL, content text NOT NULL, created_at timestamptz NOT NULL DEFAULT now());

CREATE TABLE IF NOT EXISTS security_events (
    id serial PRIMARY KEY, request_id text NOT NULL, login text NOT NULL,
    reason text NOT NULL, question text NOT NULL, created_at timestamptz NOT NULL DEFAULT now());

CREATE TABLE IF NOT EXISTS steps (
    id serial PRIMARY KEY, request_id text NOT NULL, step text NOT NULL,
    data jsonb NOT NULL, created_at timestamptz NOT NULL DEFAULT now());
CREATE INDEX IF NOT EXISTS steps_request ON steps (request_id);
