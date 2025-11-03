from core.domain.session_domain import Session
from core.ports.session_repo import SessionRepository
from uuid import UUID
from datetime import datetime, timedelta, UTC

class InMemorySessionRepository(SessionRepository):
    def __init__(self):
        self.sessions: dict[UUID, Session] = {}

    def add(self, session: Session) -> Session:
        self.sessions[session.session_id] = session
        return session

    def get_by_id(self, session_id: UUID) -> Session | None:
        return self.sessions.get(session_id)

    def get_by_user_id(self, user_id: int) -> list[Session]:
        return [s for s in self.sessions.values() if s.user_id == user_id]

    def get_active_by_user_id(self, user_id: int) -> list[Session]:
        return [s for s in self.get_by_user_id(user_id) if s.is_active()]

    def update(self, session: Session) -> Session:
        self.sessions[session.session_id] = session
        return session

    def revoke(self, session_id: UUID) -> Session:
        session = self.sessions[session_id]
        session.revoke()
        return session

    def touch(self, session_id: UUID) -> None:
        session = self.sessions.get(session_id)
        if session:
            session.touch()

    def list_recent(self, limit: int = 50) -> list[Session]:
        return sorted(self.sessions.values(), key=lambda s: s.created_at, reverse=True)[:limit]

    def delete(self, session_id: UUID) -> None:
        self.sessions.pop(session_id, None)


def test_session_repository_add_and_get():
    repo = InMemorySessionRepository()
    session = Session(user_id=1)
    repo.add(session)

    assert repo.get_by_id(session.session_id) == session
    assert repo.get_by_user_id(1)[0] == session


def test_session_repository_revoke():
    repo = InMemorySessionRepository()
    session = Session(user_id=1)
    repo.add(session)
    repo.revoke(session.session_id)

    assert repo.get_by_id(session.session_id).revoked_at is not None


def test_session_repository_touch_updates_last_active():
    repo = InMemorySessionRepository()
    session = Session(user_id=1)
    repo.add(session)
    repo.touch(session.session_id)

    assert repo.get_by_id(session.session_id).last_active_at is not None


def test_session_repository_get_active_by_user_id():
    repo = InMemorySessionRepository()
    active = Session(user_id=1, expires_at=datetime.now(UTC) + timedelta(hours=1))
    expired = Session(user_id=1, expires_at=datetime.now(UTC) - timedelta(seconds=1))
    revoked = Session(user_id=1)
    revoked.revoke()

    repo.add(active)
    repo.add(expired)
    repo.add(revoked)

    result = repo.get_active_by_user_id(1)
    assert result == [active]


def test_session_repository_list_recent():
    repo = InMemorySessionRepository()
    for i in range(3):
        repo.add(Session(user_id=i))

    recent = repo.list_recent(limit=2)
    assert len(recent) == 2
    assert recent[0].created_at >= recent[1].created_at
