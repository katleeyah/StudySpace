import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise ValueError("SECRET_KEY is not set in the environment.")

    SQLALCHEMY_DATABASE_URI = "sqlite:///studyspace.db"

    SQLALCHEMY_TRACK_MODIFICATIONS = False