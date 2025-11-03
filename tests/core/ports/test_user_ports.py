from core.domain.user_domain import User
from core.ports.user_repo import UserRepository
from typing import Optional

class InMemoryUserRepository(UserRepository):
    def __init__(self):
        self.users: dict[int, User] = {}

    def add(self, user: User) -> User:
        self.users[user.user_id] = user
        return user

    def get_by_email(self, email: str) -> User | None:
        return next((u for u in self.users.values() if u.email == email), None)

    def get_by_id(self, user_id: int) -> User | None:
        return self.users.get(user_id)

    def update(self, user: User) -> User:
        self.users[user.user_id] = user
        return user

    def list_all(self) -> list[User]:
        return list(self.users.values())

    def delete(self, user_id: int) -> None:
        self.users.pop(user_id, None)

    def get_max_user_id(self) -> Optional[int]:
        if not self.users:
            return None
        return max(u.user_id for u in self.users)

def test_user_repository_add_and_get():
    repo = InMemoryUserRepository()
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="hashed:abc123")
    repo.add(user)

    assert repo.get_by_id(1) == user
    assert repo.get_by_email("carlos@example.com") == user


def test_user_repository_update():
    repo = InMemoryUserRepository()
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="old")
    repo.add(user)

    user.change_password("new")
    repo.update(user)

    assert repo.get_by_id(1).password_hash == "new"


def test_user_repository_delete():
    repo = InMemoryUserRepository()
    user = User(user_id=1, name="Carlos", email="carlos@example.com", password_hash="abc")
    repo.add(user)
    repo.delete(1)

    assert repo.get_by_id(1) is None
