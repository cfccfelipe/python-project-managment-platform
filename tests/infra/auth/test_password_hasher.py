from infra.auth.password import Sha256PasswordHasher


def test_sha256_password_hasher_roundtrip():
    hasher = Sha256PasswordHasher()
    raw = "s3cret!"
    hashed = hasher.hash(raw)
    assert hashed.startswith("hashed:")
    assert hasher.verify(raw, hashed)
    assert not hasher.verify("wrong-password", hashed)


def test_sha256_password_hasher_with_salt_changes_output():
    hasher = Sha256PasswordHasher()
    raw = "s3cret!"
    hashed1 = hasher.hash(raw, salt="pepper1")
    hashed2 = hasher.hash(raw, salt="pepper2")
    assert hashed1 != hashed2
