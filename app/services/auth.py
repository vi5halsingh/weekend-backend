from typing import Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status
from uuid import UUID
from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.models.user import User
from app.repositories.user import user_repository
from app.schemas.auth import RegisterSchema, LoginSchema, GoogleLoginSchema

class AuthService:
    async def register(self, db: AsyncSession, register_data: RegisterSchema) -> User:
        """
        Registers a new user, hashes their password, and associates interests.
        """
        # Check if email is already taken
        existing_user: Optional[User] = await user_repository.get_by_email(db, register_data.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already registered"
            )

        # Hash credentials password
        hashed_password: str = get_password_hash(register_data.password)

        # Pre-process interest associations
        db_interests = await user_repository.get_or_create_interests(db, register_data.interests)

        # Prepare user dict
        user_dict = register_data.model_dump(exclude={"password", "interests"})
        user_dict["password_hash"] = hashed_password
        user_dict["auth_provider"] = "EMAIL"

        # Instantiate model
        new_user = User(**user_dict)
        new_user.interests = db_interests

        db.add(new_user)
        await db.commit()
        await db.refresh(new_user)
        return new_user

    async def login(self, db: AsyncSession, credentials: LoginSchema) -> Dict[str, Any]:
        """
        Authenticates email/password credentials and issues token pair.
        """
        user: Optional[User] = await user_repository.get_by_email(db, credentials.email)
        if not user or not user.password_hash:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect email or password"
            )

        if not verify_password(credentials.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect email or password"
            )

        access_token: str = create_access_token(user.id)
        refresh_token: str = create_refresh_token(user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "user": user
        }

    async def refresh_tokens(self, db: AsyncSession, refresh_token: str) -> Dict[str, Any]:
        """
        Decodes a refresh token and yields a new token pair.
        """
        payload: Dict[str, Any] = decode_token(refresh_token)
        token_type: Optional[str] = payload.get("type")
        
        if not payload or token_type != "refresh":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )

        user_id_str: Optional[str] = payload.get("sub")
        if not user_id_str:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )

        user_uuid: UUID = UUID(user_id_str)
        user: Optional[User] = await user_repository.get(db, user_uuid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )

        access_token: str = create_access_token(user.id)
        new_refresh: str = create_refresh_token(user.id)

        return {
            "access_token": access_token,
            "refresh_token": new_refresh,
            "token_type": "Bearer",
            "user": user
        }

    async def google_login(self, db: AsyncSession, data: GoogleLoginSchema) -> Dict[str, Any]:
        """
        Exchanges a verified Google credential signature for JWT token pairs.
        """
        # Lookup existing profile
        user: Optional[User] = await user_repository.get_by_google_id(db, data.google_id)
        if not user:
            # Check if email is registered under standard auth
            user = await user_repository.get_by_email(db, data.email)
            if user:
                # Link Google to standard profile
                user.google_id = data.google_id
                user.auth_provider = "GOOGLE"
                if data.profile_photo and not user.profile_photo:
                    user.profile_photo = data.profile_photo
                db.add(user)
                await db.commit()
                await db.refresh(user)
            else:
                # Provision profile stub
                user = User(
                    full_name=data.full_name,
                    email=data.email,
                    google_id=data.google_id,
                    auth_provider="GOOGLE",
                    profile_photo=data.profile_photo,
                    gender="OTHER",
                    age=18,
                    profession="Student",
                    city="Unknown",
                    state="Unknown",
                    country="Unknown",
                    latitude=Decimal("0.0"),
                    longitude=Decimal("0.0"),
                    rating=Decimal("5.00")
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)

        access_token: str = create_access_token(user.id)
        refresh_token: str = create_refresh_token(user.id)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "Bearer",
            "user": user
        }

auth_service = AuthService()
