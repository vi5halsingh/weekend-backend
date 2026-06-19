import asyncio
from sqlalchemy.future import select
from app.core.database import AsyncSessionLocal
from app.models.user import User
from app.core.security import get_password_hash
from decimal import Decimal

async def main():
    async with AsyncSessionLocal() as session:
        # Check if user already exists
        result = await session.execute(select(User).where(User.email == "test@example.com"))
        user = result.scalar_one_or_none()
        if user:
            print("User test@example.com already exists!")
            return
            
        # Create user
        new_user = User(
            full_name="Test User",
            email="test@example.com",
            password_hash=get_password_hash("password"),
            auth_provider="EMAIL",
            gender="MALE",
            age=25,
            profession="Developer",
            city="Mountain View",
            state="California",
            country="USA",
            latitude=Decimal("37.4220"),
            longitude=Decimal("-122.0841"),
            phone_number="1234567890",
            whatsapp_number="1234567890",
            rating=Decimal("5.00")
        )
        session.add(new_user)
        await session.commit()
        print("Created test@example.com user successfully!")

if __name__ == "__main__":
    asyncio.run(main())
