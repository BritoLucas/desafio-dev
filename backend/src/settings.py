from prettyconf import config

DATABASE_URL: str = config("DATABASE_URL")
GITHUB_CLIENT_ID: str = config("GITHUB_CLIENT_ID")
GITHUB_CLIENT_SECRET: str = config("GITHUB_CLIENT_SECRET")
JWT_SECRET: str = config("JWT_SECRET")
JWT_EXPIRE_HOURS: int = config("JWT_EXPIRE_HOURS", default=24, cast=int)
FRONTEND_URL: str = config("FRONTEND_URL", default="http://localhost:5173")
BACKEND_URL: str = config("BACKEND_URL", default="http://localhost:8000")
