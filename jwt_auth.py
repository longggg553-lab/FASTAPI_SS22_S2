import os

import jwt
from datetime import datetime
from datetime import timedelta
from datetime import timezone
from dotenv import load_dotenv

load_dotenv()

MEDCARE_SECRET_KEY = os.getenv("MEDCARE_SECRET_KEY")
ALGORITHM = "HS256"


def create_access_token(username: str, role: str):
    now = datetime.now(timezone.utc)

    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=20)
    }

    token = jwt.encode(
        payload,
        MEDCARE_SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def decode_access_token(token: str):
    payload = jwt.decode(
        token,
        MEDCARE_SECRET_KEY,
        algorithms=[ALGORITHM]
    )

    return payload