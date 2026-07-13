from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.security import hash_password
from app.models.usuario import Usuario
from app.modules.security.repository import SecurityRepository
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserRead, UserUpdate


class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.security = SecurityRepository(db)

    @staticmethod
    def _to_read(user: Usuario) -> UserRead:
        return UserRead(
            id=user.id,
            name=user.nombre,
            email=user.correo,
            active=user.activo,
            role=user.role,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login=user.ultimo_login,
        )

    def list(
        self,
        *,
        query: str | None = None,
        role_code: str | None = None,
        active: bool | None = None,
    ) -> list[UserRead]:
        return [
            self._to_read(user)
            for user in self.users.list(query=query, role_code=role_code, active=active)
        ]

    def get(self, user_id: int) -> UserRead:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundException("Usuario", user_id)
        return self._to_read(user)

    def create(self, data: UserCreate) -> UserRead:
        if self.users.get_by_email(str(data.email)) is not None:
            raise ConflictException("Ya existe un usuario con ese correo.")
        role = self.security.get_role_by_code(data.role_code.upper())
        if role is None or not role.active:
            raise NotFoundException("Rol", data.role_code)
        user = Usuario(
            nombre=data.name.strip(),
            correo=str(data.email).lower(),
            password=hash_password(data.password),
            rol=role.name,
            activo=data.active,
            role=role,
        )
        try:
            self.users.add(user)
            self.users.commit()
            self.db.refresh(user)
        except Exception:
            self.users.rollback()
            raise
        return self._to_read(user)

    def update(self, user_id: int, data: UserUpdate) -> UserRead:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundException("Usuario", user_id)
        if data.email is not None and str(data.email).lower() != user.correo.lower():
            if self.users.get_by_email(str(data.email)) is not None:
                raise ConflictException("Ya existe un usuario con ese correo.")
            user.correo = str(data.email).lower()
        if data.name is not None:
            user.nombre = data.name.strip()
        if data.password is not None:
            user.password = hash_password(data.password)
        if data.active is not None:
            user.activo = data.active
        if data.role_code is not None:
            role = self.security.get_role_by_code(data.role_code.upper())
            if role is None or not role.active:
                raise NotFoundException("Rol", data.role_code)
            user.role = role
            user.rol = role.name
        try:
            self.users.commit()
            self.db.refresh(user)
        except Exception:
            self.users.rollback()
            raise
        return self._to_read(user)

    def change_status(self, user_id: int, active: bool, *, current_user_id: int) -> UserRead:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundException("Usuario", user_id)
        if user.id == current_user_id and not active:
            raise BadRequestException("No puedes desactivar tu propia cuenta.")
        user.activo = active
        try:
            self.users.commit()
            self.db.refresh(user)
        except Exception:
            self.users.rollback()
            raise
        return self._to_read(user)

    def reset_password(self, user_id: int, new_password: str) -> None:
        user = self.users.get(user_id)
        if user is None:
            raise NotFoundException("Usuario", user_id)
        user.password = hash_password(new_password)
        try:
            self.users.commit()
        except Exception:
            self.users.rollback()
            raise
