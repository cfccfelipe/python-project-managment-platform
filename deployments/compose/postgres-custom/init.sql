-- STEP 0: EXTENSIONS AND SECURITY
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
REVOKE ALL ON SCHEMA public FROM PUBLIC;
REVOKE CONNECT ON DATABASE projectpulse FROM PUBLIC;

-- STEP 1: FUNCTIONAL ROLES
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'developer_role') THEN
    CREATE ROLE developer_role;
  END IF;
END $$;

DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'admin_role') THEN
    CREATE ROLE admin_role;
  END IF;
END $$;

DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'readonly_role') THEN
    CREATE ROLE readonly_role;
  END IF;
END $$;

DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'migration_role') THEN
    CREATE ROLE migration_role;
  END IF;
END $$;

-- STEP 2: USER ROLES
DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'felipe') THEN
    CREATE ROLE felipe LOGIN PASSWORD 'secure123';
  END IF;
END $$;

DO $$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'nobody') THEN
    CREATE ROLE nobody LOGIN PASSWORD 'secure123';
  END IF;
END $$;


GRANT developer_role TO felipe;
GRANT admin_role TO nobody;

-- STEP 3: SCHEMA CREATION
CREATE SCHEMA IF NOT EXISTS users;
CREATE SCHEMA IF NOT EXISTS reference;
CREATE SCHEMA IF NOT EXISTS projects;
CREATE SCHEMA IF NOT EXISTS documents;
CREATE SCHEMA IF NOT EXISTS audit;

-- STEP 4: USERS TABLES
CREATE TABLE IF NOT EXISTS users.users (
  user_id SERIAL PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE NOT NULL,
  password_hash TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS users.sessions (
  session_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id INT NOT NULL REFERENCES users.users(user_id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  last_active_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ,
  ip_address TEXT,
  user_agent TEXT,
  revoked_at TIMESTAMPTZ,
  meta_data JSONB
);

-- STEP 5: REFERENCE TABLES
CREATE TABLE IF NOT EXISTS reference.feature_reference (
  feature_id SERIAL PRIMARY KEY,
  feature TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.tech_stack_reference (
  tech_id SERIAL PRIMARY KEY,
  technology TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.access_role_reference (
  role_id SERIAL PRIMARY KEY,
  role TEXT UNIQUE NOT NULL,
  capabilities TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.license_reference (
  license_id SERIAL PRIMARY KEY,
  license_name TEXT UNIQUE NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS reference.phase_reference (
  phase_id SERIAL PRIMARY KEY,
  phase_name TEXT UNIQUE NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS reference.decision_type_reference (
  type_id SERIAL PRIMARY KEY,
  type_name TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS reference.tag_reference (
  tag_id SERIAL PRIMARY KEY,
  tag TEXT UNIQUE NOT NULL,
  category TEXT
);

CREATE TABLE IF NOT EXISTS reference.filetype_reference (
  filetype_id SERIAL PRIMARY KEY,
  extension TEXT UNIQUE NOT NULL,
  mime_type TEXT NOT NULL,
  description TEXT
);

CREATE TABLE IF NOT EXISTS reference.storage_reference (
  storage_id SERIAL PRIMARY KEY,
  provider TEXT NOT NULL,
  location TEXT NOT NULL,
  retention_policy TEXT
);

CREATE TABLE IF NOT EXISTS reference.priority_reference (
  priority_id SERIAL PRIMARY KEY,
  priority_name TEXT UNIQUE NOT NULL
);

-- STEP 6: PROJECT TABLES
CREATE TABLE IF NOT EXISTS projects.projects (
  project_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  title TEXT NOT NULL,
  description TEXT,
  endpoints JSONB,
  settings JSONB,
  owner_id INT REFERENCES users.users(user_id),
  image_url TEXT,
  phase_id INT REFERENCES reference.phase_reference(phase_id),
  version NUMERIC DEFAULT 0.1,
  license_id INT REFERENCES reference.license_reference(license_id),
  priority_id INT REFERENCES reference.priority_reference(priority_id),
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ,
  updated_by INT REFERENCES users.users(user_id),
  deleted_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS projects.project_collaborators (
  project_id UUID REFERENCES projects.projects(project_id) ON DELETE CASCADE,
  user_id INT REFERENCES users.users(user_id) ON DELETE CASCADE,
  role TEXT CHECK (role IN ('viewer', 'editor')) NOT NULL,
  invited_by INT REFERENCES users.users(user_id),
  invited_at TIMESTAMPTZ DEFAULT NOW(),
  PRIMARY KEY (project_id, user_id)
);

CREATE TABLE IF NOT EXISTS projects.project_feature (
  project_feature_id SERIAL PRIMARY KEY,
  project_id UUID NOT NULL REFERENCES projects.projects(project_id) ON DELETE CASCADE,
  feature_id INT NOT NULL REFERENCES reference.feature_reference(feature_id)
);

CREATE TABLE IF NOT EXISTS projects.project_tech_stack (
  project_tech_id SERIAL PRIMARY KEY,
  project_id UUID NOT NULL REFERENCES projects.projects(project_id) ON DELETE CASCADE,
  tech_id INT NOT NULL REFERENCES reference.tech_stack_reference(tech_id)
);

CREATE TABLE IF NOT EXISTS projects.project_tag (
  project_tag_id SERIAL PRIMARY KEY,
  project_id UUID NOT NULL REFERENCES projects.projects(project_id),
  tag_id INT NOT NULL REFERENCES reference.tag_reference(tag_id)
);

-- STEP 7: DOCUMENT TABLES
-- STEP 7: DOCUMENT TABLES
CREATE TABLE IF NOT EXISTS documents.documents (
  document_id SERIAL PRIMARY KEY,
  project_id UUID NOT NULL REFERENCES projects.projects(project_id),
  filename TEXT NOT NULL,
  uploaded_at TIMESTAMPTZ DEFAULT NOW(),
  filetype_id INT NOT NULL REFERENCES reference.filetype_reference(filetype_id),
  uploaded_by TEXT,
  storage_id INT NOT NULL REFERENCES reference.storage_reference(storage_id),
  image_url TEXT,
  version NUMERIC DEFAULT 0.1,
  priority_id INT REFERENCES reference.priority_reference(priority_id),
  phase_id INT REFERENCES reference.phase_reference(phase_id),
  description TEXT,
  checksum TEXT UNIQUE,
  custom_properties JSONB,
  deleted_at TIMESTAMPTZ,
  updated_at TIMESTAMPTZ,                          -- ✅ trazabilidad de edición
  updated_by INT REFERENCES users.users(user_id)   -- ✅ autor de la edición
);

-- STEP 8: AUDIT TABLE
CREATE TABLE IF NOT EXISTS audit.audit_log (
  id SERIAL PRIMARY KEY,
  schema_name TEXT,
  table_name TEXT,
  operation TEXT,
  actor TEXT,
  timestamp TIMESTAMPTZ DEFAULT NOW(),
  details JSONB
);

-- STEP 9: PRIVILEGES AND OWNERSHIP

-- DEVELOPER ROLE
GRANT USAGE, CREATE ON SCHEMA projects, documents, reference TO developer_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA projects, documents, reference TO developer_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA projects, documents, reference TO developer_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA projects, documents, reference, users GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO developer_role;

-- ADMIN ROLE
GRANT ALL PRIVILEGES ON SCHEMA projects, documents, reference, users, audit TO admin_role;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA projects, documents, reference, users, audit TO admin_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA projects, documents, reference, users, audit TO admin_role;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO admin_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA projects, documents, reference, users, audit GRANT ALL ON TABLES TO admin_role;

-- READONLY ROLE
GRANT USAGE ON SCHEMA projects, documents, reference, users TO readonly_role;
GRANT SELECT ON ALL TABLES IN SCHEMA projects, documents, reference, users TO readonly_role;
ALTER DEFAULT PRIVILEGES IN SCHEMA projects, documents, reference, users GRANT SELECT ON TABLES TO readonly_role;

-- MIGRATION ROLE
GRANT USAGE, CREATE ON SCHEMA projects, documents, reference, users TO migration_role;
GRANT SELECT, INSERT, UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA projects, documents, reference, users TO migration_role;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA projects, documents, reference, users TO migration_role;

-- OWNERSHIP
ALTER SCHEMA documents OWNER TO admin_role;
ALTER SCHEMA projects OWNER TO admin_role;
ALTER SCHEMA reference OWNER TO admin_role;
ALTER SCHEMA users OWNER TO admin_role;
ALTER SCHEMA audit OWNER TO admin_role;
