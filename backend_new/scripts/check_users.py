#!/usr/bin/env python3
"""
Check existing users and reset admin password.
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import AsyncSessionLocal
from app.models import User
from app.core.security import get_password_hash
from sqlalchemy import select


async def main():
    print("\n" + "="*60)
    print("User Account Check")
    print("="*60)
    
    async with AsyncSessionLocal() as session:
        # Get all users
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        print(f"\nFound {len(users)} user(s):")
        for user in users:
            print(f"  • Username: {user.username}")
            print(f"    Email: {user.email}")
            print(f"    Full Name: {user.full_name}")
            print(f"    Active: {user.is_active}")
            print()
        
        if not users:
            print("No users found! Creating admin user...")
            admin = User(
                username="admin",
                email="admin@example.com",
                full_name="Administrator",
                hashed_password=get_password_hash("admin123"),
                is_active=True
            )
            session.add(admin)
            await session.commit()
            print("✓ Admin user created!")
            print("  Username: admin")
            print("  Password: admin123")
        else:
            # Reset admin password
            admin = next((u for u in users if u.username == "admin"), None)
            if admin:
                admin.hashed_password = get_password_hash("admin123")
                await session.commit()
                print("✓ Admin password reset to: admin123")
            else:
                print("⚠ No admin user found")
    
    print("\n" + "="*60)
    print("Done!")
    print("="*60 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
