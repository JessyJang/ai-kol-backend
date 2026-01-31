#!/usr/bin/env python3
"""
Database initialization script.
Creates all tables defined in SQLAlchemy models.
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.core.database import engine, Base
from app.models import User, Project, KOL, ProjectKOLList, Task


async def init_database():
    """
    Initialize database by creating all tables.
    """
    print("\n" + "="*60)
    print("Database Initialization")
    print("="*60)
    print(f"\nCreating tables...")
    
    try:
        async with engine.begin() as conn:
            # Drop all tables (optional - use with caution)
            # await conn.run_sync(Base.metadata.drop_all)
            
            # Create all tables
            await conn.run_sync(Base.metadata.create_all)
        
        print("✓ All tables created successfully!")
        print("\nCreated tables:")
        print("  • users")
        print("  • projects")
        print("  • kols")
        print("  • project_kol_list")
        print("  • tasks")
        print("\n" + "="*60)
        print("✓ Database initialization complete!")
        print("="*60 + "\n")
        
    except Exception as e:
        print(f"✗ Error creating tables: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(init_database())
