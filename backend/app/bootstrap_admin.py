from __future__ import annotations

import asyncio
from getpass import getpass

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.security import get_password_hash
from app.models.user import User, UserRole, UserStatus


async def create_first_admin() -> None:
    async with AsyncSessionLocal() as db:
        existing = await db.execute(select(User.id).where(User.is_superuser.is_(True)).limit(1))
        if existing.scalar_one_or_none() is not None:
            raise RuntimeError("A super administrator already exists; use user management to add another.")

        email = input("Administrator email: ").strip().lower()
        username = input("Administrator username: ").strip()
        full_name = input("Administrator full name: ").strip()
        password = getpass("Administrator password (12+ characters): ")
        confirmation = getpass("Confirm password: ")

        if not email or not username or not full_name:
            raise ValueError("Email, username, and full name are required.")
        if len(password) < 12:
            raise ValueError("Password must contain at least 12 characters.")
        if len(password.encode("utf-8")) > 72:
            raise ValueError("Password must not exceed 72 UTF-8 bytes.")
        if password != confirmation:
            raise ValueError("The passwords do not match.")

        user = User(
            email=email,
            username=username,
            full_name=full_name,
            hashed_password=get_password_hash(password),
            role=UserRole.SUPER_ADMIN,
            status=UserStatus.ACTIVE,
            is_superuser=True,
            is_verified=True,
            language="fr",
            timezone="Africa/Casablanca",
        )
        db.add(user)
        await db.commit()
        print(f"Administrator account created for {email}.")


if __name__ == "__main__":
    asyncio.run(create_first_admin())
