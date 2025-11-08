#!/usr/bin/env python3
"""Fake data generator for ProjectPulse database — aligned with schema and audit"""

import json
import random
import uuid
from datetime import datetime, timedelta
from infra.config.bunddle import settings
import psycopg2
import psycopg2.extras

from infra.auth.password import Sha256PasswordHasher, BcryptPasswordHasher
from faker import Faker

fake = Faker(["en_US"])


def get_connection():
    return psycopg2.connect(
        dbname=settings.db.db_name, user=settings.db.db_user,
        password=settings.db.db_password, host=settings.db.db_host, port= settings.db.db_port
    )

def test_connection():
    try:
        conn = get_connection()
        print(f"✅ Connected to {settings.db.db_host}:{settings.db.db_port}")
        conn.close()
    except Exception as e:
        raise RuntimeError(f"❌ Connection failed: {e}")



if settings.auth.password_algorithm == "bcrypt":
    hasher = BcryptPasswordHasher(rounds=settings.auth.password_salt_rounds)
elif settings.auth.password_algorithm == "sha256":
    hasher = Sha256PasswordHasher(salt=settings.auth.password_salt)
else:
    raise ValueError(f"Unsupported password algorithm: {settings.auth.password_algorithm}")

def generate_users(conn):
    cur = conn.cursor()

    # Usuarios fijos con contraseñas conocidas
    raw_users = {
        "alice@example.com": ("Alice Johnson", "alice123"),
        "bob@example.com": ("Bob Martinez", "bob123"),
        "carlos@example.com": ("Carlos Cortés", "carlos123"),
        "diana@example.com": ("Diana López", "diana123"),
        "ethan@example.com": ("Ethan Kim", "ethan123"),
        "fatima@example.com": ("Fatima Singh", "fatima123"),
        "george@example.com": ("George Wang", "george123"),
        "hana@example.com": ("Hana Suzuki", "hana123"),
        "ivan@example.com": ("Ivan Petrov", "ivan123"),
        "julia@example.com": ("Julia Nunes", "julia123"),
    }

    # Verificar usuarios existentes
    cur.execute("SELECT email FROM users.users")
    existing = {r[0] for r in cur.fetchall()}

    # Preparar datos con hash configurado
    data = []
    for email, (name, password) in raw_users.items():
        if email not in existing:
            hashed = hasher.hash(password)
            data.append((name, email, hashed))

    # Insertar si hay nuevos
    if data:
        psycopg2.extras.execute_values(
            cur,
            "INSERT INTO users.users (name, email, password_hash) VALUES %s",
            data,
        )

    conn.commit()
    cur.close()

    # Mostrar credenciales para pruebas
    print("\n🔐 Usuarios generados:")
    for email, (_, password) in raw_users.items():
        print(f"  {email:<25} → {password}")


def generate_sessions(conn, count=20):
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users.users")
    user_ids = [r[0] for r in cur.fetchall()]
    if not user_ids:
        return

    data = []
    for _ in range(count):
        created = fake.date_time_between(start_date="-30d")
        meta_data = {
            "browser": fake.chrome(),
            "device": random.choice(["Desktop", "Mobile"]),
            "location": fake.city(),
        }
        data.append(
            (
                str(uuid.uuid4()),
                random.choice(user_ids),
                created,
                created + timedelta(hours=random.randint(1, 48)),
                created + timedelta(days=30),
                fake.ipv4(),
                fake.user_agent(),
                None,
                json.dumps(meta_data),
            )
        )
    psycopg2.extras.execute_values(
        cur,
        """INSERT INTO users.sessions (
            session_id, user_id, created_at, last_active_at, expires_at,
            ip_address, user_agent, revoked_at, meta_data
        ) VALUES %s""",
        data,
    )
    conn.commit()
    cur.close()


def generate_reference(conn):
    cur = conn.cursor()
    cur.executemany(
        "INSERT INTO reference.feature_reference (feature) VALUES (%s)",
        [(f,) for f in ["Login", "Export", "Analytics"]],
    )
    cur.executemany(
        "INSERT INTO reference.tech_stack_reference (technology) VALUES (%s)",
        [(t,) for t in ["Python", "Docker", "PostgreSQL"]],
    )
    cur.executemany(
        "INSERT INTO reference.access_role_reference (role, capabilities) VALUES (%s, %s)",
        [("Admin", "all"), ("Editor", "write"), ("Viewer", "read")],
    )
    cur.executemany(
        "INSERT INTO reference.license_reference (license_name, description) VALUES (%s, %s)",
        [("MIT", "Permissive"), ("GPL", "Copyleft")],
    )
    cur.executemany(
        "INSERT INTO reference.phase_reference (phase_name, description) VALUES (%s, %s)",
        [("Planning", "Initial"), ("Development", "Active")],
    )
    cur.executemany(
        "INSERT INTO reference.decision_type_reference (type_name) VALUES (%s)",
        [("Approve",), ("Reject",)],
    )
    cur.executemany(
        "INSERT INTO reference.tag_reference (tag, category) VALUES (%s, %s)",
        [("Security", "Compliance"), ("UI", "Design")],
    )
    cur.executemany(
        "INSERT INTO reference.filetype_reference (extension, mime_type, description) VALUES (%s, %s, %s)",
        [("pdf", "application/pdf", "PDF"), ("txt", "text/plain", "Text")],
    )
    cur.executemany(
        "INSERT INTO reference.storage_reference (provider, location, retention_policy) VALUES (%s, %s, %s)",
        [("AWS", "us-east-1", "30d")],
    )
    cur.executemany(
        "INSERT INTO reference.priority_reference (priority_name) VALUES (%s)",
        [("Low",), ("High",)],
    )
    conn.commit()
    cur.close()


import random
import json
from datetime import datetime
import psycopg2.extras
from faker import Faker

fake = Faker()

# Lista fija de imágenes reales (puedes extenderla)
REAL_IMAGE_URLS = [
    "https://images.unsplash.com/photo-1503023345310-bd7c1de61c7d",
    "https://images.unsplash.com/photo-1522202176988-66273c2fd55f",
    "https://images.unsplash.com/photo-1581091870622-1e7b9c7f1f5c",
    "https://images.unsplash.com/photo-1607746882042-944635dfe10e",
    "https://images.unsplash.com/photo-1612831455543-9f9b6f9f9f9f",
    "https://picsum.photos/id/1015/600/400",
    "https://picsum.photos/id/1025/600/400",
    "https://picsum.photos/id/1035/600/400",
]

def generate_projects(conn, count=10):
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users.users")
    users = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT phase_id FROM reference.phase_reference")
    phases = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT license_id FROM reference.license_reference")
    licenses = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT priority_id FROM reference.priority_reference")
    priorities = [r[0] for r in cur.fetchall()]
    if not users or not phases or not licenses or not priorities:
        return

    data = []
    for _ in range(count):
        data.append(
            (
                fake.catch_phrase(),
                fake.text(100),
                json.dumps({"api": fake.url()}),
                json.dumps({"setting": fake.word()}),
                random.choice(users),
                random.choice(REAL_IMAGE_URLS),
                random.choice(phases),
                0.1,
                random.choice(licenses),
                random.choice(priorities),
                datetime.now(),
                datetime.now(),
                random.choice(users),
                None,
            )
        )

    psycopg2.extras.execute_values(
        cur,
        """INSERT INTO projects.projects (
            title, description, endpoints, settings, owner_id, image_url,
            phase_id, version, license_id, priority_id,
            created_at, updated_at, updated_by, deleted_at
        ) VALUES %s""",
        data,
    )
    conn.commit()
    cur.close()


import psycopg2.extras
from datetime import datetime
import random

def generate_collaborators(conn, count=20):
    cur = conn.cursor()

    cur.execute("SELECT project_id FROM projects.projects")
    projects = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT user_id FROM users.users")
    users = [r[0] for r in cur.fetchall()]
    if not projects or not users:
        cur.close()
        return

    seen = set()
    data = []
    attempts = 0
    max_attempts = count * 5

    while len(data) < count and attempts < max_attempts:
        project_id = random.choice(projects)
        user_id = random.choice(users)
        key = (project_id, user_id)
        if key in seen:
            attempts += 1
            continue
        seen.add(key)
        invited_by = random.choice(users)
        role = random.choice(["viewer", "editor"])  # ✅ solo roles válidos
        invited_at = datetime.utcnow()
        data.append((project_id, user_id, role, invited_by, invited_at))
        attempts += 1

    psycopg2.extras.execute_values(
        cur,
        """
        INSERT INTO projects.project_collaborators (
            project_id, user_id, role, invited_by, invited_at
        ) VALUES %s
        ON CONFLICT (project_id, user_id) DO NOTHING
        """,
        data,
    )

    conn.commit()
    cur.close()



def generate_documents(conn, count=20):
    cur = conn.cursor()
    cur.execute("SELECT project_id FROM projects.projects")
    projects = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT user_id FROM users.users")
    users = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT filetype_id FROM reference.filetype_reference")
    filetypes = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT storage_id FROM reference.storage_reference")
    storages = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT priority_id FROM reference.priority_reference")
    priorities = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT phase_id FROM reference.phase_reference")
    phases = [r[0] for r in cur.fetchall()]
    if not projects or not users or not filetypes or not storages:
        cur.close()
        return

    REAL_IMAGE_URLS = [
        "https://images.unsplash.com/photo-1503023345310-bd7c1de61c7d",
        "https://images.unsplash.com/photo-1522202176988-66273c2fd55f",
        "https://picsum.photos/id/1015/600/400",
        "https://picsum.photos/id/1025/600/400",
    ]

    data = []
    for _ in range(count):
        props = {
            "reviewed": random.choice([True, False]),
            "tags": [fake.word(), fake.word()],
            "source": random.choice(["internal", "external"]),
        }
        data.append(
            (
                random.choice(projects),
                fake.file_name(),
                datetime.utcnow(),
                random.choice(filetypes),
                random.choice(users),  # uploaded_by
                random.choice(storages),
                random.choice(REAL_IMAGE_URLS),
                0.1,
                random.choice(priorities),
                random.choice(phases),
                fake.text(100),
                fake.sha1(),
                json.dumps(props),
                None,
            )
        )

    psycopg2.extras.execute_values(
        cur,
        """INSERT INTO documents.documents (
            project_id, filename, uploaded_at, filetype_id, uploaded_by,
            storage_id, image_url, version, priority_id, phase_id,
            description, checksum, custom_properties, deleted_at
        ) VALUES %s""",
        data,
    )

    conn.commit()
    cur.close()


def generate_audit_log(conn, count=20):
    cur = conn.cursor()
    for _ in range(count):
        cur.execute(
            """
            INSERT INTO audit.audit_log (
                schema_name, table_name, operation, actor, details
            ) VALUES
        (
            %s,  -- schema_name
            %s,  -- table_name
            %s,  -- operation
            %s,  -- actor
            %s   -- details (JSONB)
        )
        """,
            (
                random.choice(["users", "projects", "documents", "reference"]),
                random.choice(
                    [
                        "users",
                        "sessions",
                        "projects",
                        "project_collaborators",
                        "documents",
                        "feature_reference",
                        "tag_reference",
                    ]
                ),
                random.choice(["INSERT", "UPDATE", "DELETE"]),
                fake.user_name(),
                json.dumps(
                    {
                        "ip": fake.ipv4(),
                        "timestamp": datetime.now().isoformat(),
                        "summary": fake.sentence(),
                        "context": fake.text(50),
                    }
                ),
            ),
        )
    conn.commit()
    cur.close()


def main():
    print("=" * 60)
    print("🧪 FAKE DATA GENERATOR — PROJECTPULSE")
    print("=" * 60)
    test_connection()
    conn = get_connection()
    try:

        generate_users(conn)
        generate_sessions(conn)
        generate_reference(conn)
        generate_projects(conn)
        generate_collaborators(conn)
        generate_documents(conn)
        generate_audit_log(conn)
        print("✅ Data generation complete")
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
