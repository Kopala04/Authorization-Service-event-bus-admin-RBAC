from passlib.context import CryptContext

_pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password exceeds bcrypt 72-byte limit.")
    return _pwd.hash(password)



def verify_password(password: str, password_hash: str) -> bool:
    return _pwd.verify(password, password_hash)
