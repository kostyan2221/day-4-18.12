from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, hash_password, verify_password

from .models import User
from .repository import UserRepository
from .schemas import LoginRequest, UserCreate

class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.repo = UserRepository(db)

    async def register(self, data: UserCreate) -> User:
        if await self.repo.get_by_email(data.email):
            raise HTTPException(status_code=409, detail="Email уже зарегистрирован")
        user = User(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            role=data.role,
        )
        return await self.repo.create(user)

    async def login(self, data: LoginRequest) -> str:
        user = await self.repo.get_by_email(data.email)
        if not user or not verify_password(data.password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Неверный email или пароль")
        if not user.is_active:
            raise HTTPException(status_code=403, detail="Пользователь заблокирован")
        return create_access_token(subject=str(user.id), role=user.role)

    async def get_user_by_id(self, user_id: int) -> User | None:
        return await self.repo.get_by_id(user_id)

    async def list_users(self) -> list[User]:
        return await self.repo.list_all()
