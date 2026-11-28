import os

from dotenv import load_dotenv


load_dotenv()


def get_bool_env(
    name: str,
    default: bool = False,
) -> bool:
    raw_value = os.getenv(
        name,
        str(default),
    )

    return raw_value.strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


DATABASE_URL = os.environ["DATABASE_URL"]

SQL_ECHO = get_bool_env(
    "SQL_ECHO",
    default=False,
)

SECRET_KEY = os.getenv("SECRET_KEY", "default-secret")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_DAYS = int(os.getenv("ACCESS_TOKEN_EXPIRE_DAYS", 30))