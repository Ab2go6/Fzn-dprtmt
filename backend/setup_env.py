from __future__ import annotations

import secrets
from pathlib import Path


ENV_FILE = Path(__file__).with_name(".env")


def main() -> None:
    content = ENV_FILE.read_text(encoding="utf-8") if ENV_FILE.exists() else ""
    values = {
        line.split("=", 1)[0].strip(): line.split("=", 1)[1].strip()
        for line in content.splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    }
    environment = values.get("ENVIRONMENT", "development").lower()
    secret_key = values.get("SECRET_KEY", "")

    if environment == "production" and len(secret_key) < 32:
        raise SystemExit("Production .env requires a unique SECRET_KEY of at least 32 characters.")

    if not ENV_FILE.exists():
        content = "\n".join(
            [
                "ENVIRONMENT=development",
                "DATABASE_URL=sqlite+aiosqlite:///./fouzana.db",
                "CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173",
                "DEFAULT_LANGUAGE=fr",
                "DEFAULT_CURRENCY=MAD",
                "DEFAULT_TIMEZONE=Africa/Casablanca",
                "",
            ]
        )

    if len(secret_key) < 32:
        secret_key = secrets.token_urlsafe(48)
        lines = content.splitlines()
        secret_line = f"SECRET_KEY={secret_key}"
        for index, line in enumerate(lines):
            if line.split("=", 1)[0].strip() == "SECRET_KEY":
                lines[index] = secret_line
                break
        else:
            lines.append(secret_line)
        content = "\n".join(lines) + "\n"
        print("Generated a unique signing key for this development installation.")
    else:
        print("Keeping the configured signing key.")

    ENV_FILE.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
