import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "clave_secreta")
    SQLALCHEMY_DATABASE_URI = (
        f"postgresql://{os.environ.get('POSTGRES_USER','postgres')}:"
        f"{os.environ.get('POSTGRES_PASSWORD','admin')}@"
        f"{os.environ.get('POSTGRES_HOST','localhost')}:"
        f"{os.environ.get('POSTGRES_PORT','5432')}/"
        f"{os.environ.get('POSTGRES_DB','users')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
