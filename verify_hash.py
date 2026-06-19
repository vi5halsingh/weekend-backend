import asyncio
from sqlalchemy.future import select
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import verify_password

async def main():
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(User).where(User.email == "test@example.com"))
        user = result.scalar_one_or_none()
        if not user:
            print("User test@example.com not found!")
            return
        
        print("User password_hash in DB:", user.password_hash)
        is_verified = verify_password("password", user.password_hash)
        print("Does 'password' match hash?", is_verified)

if __name__ == "__main__":
    asyncio.run(main())
