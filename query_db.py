import asyncio
from sqlalchemy import text
from app.core.database import async_engine, AsyncSessionLocal
from app.models.user import User
from sqlalchemy.future import select

async def main():
    print("Connecting to database...")
    async with async_engine.connect() as conn:
        # Check tables
        result = await conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'"))
        tables = [row[0] for row in result.fetchall()]
        print("Tables in database:", tables)
        
    async with AsyncSessionLocal() as session:
        # Query users
        result = await session.execute(select(User))
        users = result.scalars().all()
        print(f"Total users: {len(users)}")
        for u in users:
            print(f"User ID: {u.id}, Email: {u.email}, Full Name: {u.full_name}, Auth Provider: {u.auth_provider}")

if __name__ == "__main__":
    asyncio.run(main())
