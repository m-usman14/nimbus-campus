import os


def database_url():
    url = os.getenv("DATABASE_URL", "sqlite:///nimbus.db")
    if url.startswith("mssql+pyodbc://"):
        return url
    if url.startswith("mssql://"):
        return url.replace("mssql://", "mssql+pyodbc://", 1)
    if url.startswith("Server=") or url.startswith("server="):
        return "mssql+pyodbc:///?odbc_connect=" + os.getenv("DATABASE_URL")
    return url


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me")
    SQLALCHEMY_DATABASE_URI = database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
