from __future__ import annotations

from pathlib import Path


ENV_FILE = Path(__file__).with_name(".env")
LOCAL_BACKEND_URLS = {
    "http://localhost:8000/api/v1",
    "http://127.0.0.1:8000/api/v1",
}


def main() -> None:
    if not ENV_FILE.exists():
        ENV_FILE.write_text(
            "VITE_API_URL=/api/v1\n"
            "VITE_APP_TITLE=FOUZANA ERP\n"
            "VITE_DEFAULT_LANGUAGE=fr\n"
            "VITE_DEFAULT_CURRENCY=MAD\n",
            encoding="utf-8",
        )
        print("Created frontend/.env with same-origin API routing.")
        return

    lines = ENV_FILE.read_text(encoding="utf-8").splitlines()
    updated = False
    for index, line in enumerate(lines):
        key, separator, value = line.partition("=")
        if separator and key.strip() == "VITE_API_URL" and value.strip() in LOCAL_BACKEND_URLS:
            lines[index] = "VITE_API_URL=/api/v1"
            updated = True
    if updated:
        ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("Updated the local API URL to support browser clients on the office LAN.")
    else:
        print("Keeping the configured frontend environment.")


if __name__ == "__main__":
    main()
