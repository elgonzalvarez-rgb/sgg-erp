from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictException, NotFoundException
from app.core.security import crear_token, hash_password, verificar_password
from app.models.usuario import Usuario
from app.modules.security.models import Role
from app.modules.usuarios.schemas import UserCreate, UserSession, UserUpdate
from app.modules.security.session_service import SessionService


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def _query(self):
        return select(Usuario).options(
            selectinload(Usuario.role).selectinload(Role.permissions)
        )

    def authenticate(self, correo: str, password: str) -> Usuario | None:
        stmt = self._query().where(func.lower(Usuario.correo) == correo.lower())
        usuario = self.db.scalar(stmt)
        if usuario is None or not usuario.activo:
            return None
        if not verificar_password(password, usuario.password):
            return None

        usuario.ultimo_login = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(usuario)
        return self.get(usuario.id)

    def access_token(self, usuario: Usuario) -> str:
        return SessionService(self.db).create(usuario.id)[0]

    @staticmethod
    def session(usuario: Usuario) -> UserSession:
        role_code = usuario.role.code if usuario.role else usuario.rol.upper()
        role_name = usuario.role.name if usuario.role else usuario.rol
        permissions = sorted(
            permission.code
            for permission in (usuario.role.permissions if usuario.role else [])
            if permission.active
        )
        return UserSession(
            id=usuario.id,
            nombre=usuario.nombre,
            correo=usuario.correo,
            activo=usuario.activo,
            role_code=role_code,
            role_name=role_name,
            permissions=permissions,
        )

    def list(self) -> list[Usuario]:
        stmt = self._query().order_by(Usuario.nombre)
        return list(self.db.scalars(stmt).unique().all())

    def get(self, user_id: int) -> Usuario:
        usuario = self.db.scalar(self._query().where(Usuario.id == user_id))
        if usuario is None:
            raise NotFoundException("Usuario", user_id)
        return usuario

    def _get_role(self, role_code: str) -> Role:
        role = self.db.scalar(
            select(Role).where(Role.code == role_code.upper(), Role.active.is_(True))
        )
        if role is None:
            raise NotFoundException("Rol", role_code)
        return role

    def create(self, data: UserCreate) -> Usuario:
        existing = self.db.scalar(
            select(Usuario).where(func.lower(Usuario.correo) == data.correo.lower())
        )
        if existing:
            raise ConflictException("Ya existe un usuario con ese correo.")
        if data.activo:
            from app.modules.commercial_experience.service import CommercialExperienceService
            try:
                CommercialExperienceService(self.db).ensure_user_capacity()
            except ValueError as exc:
                raise ConflictException(str(exc)) from exc

        role = self._get_role(data.role_code)
        usuario = Usuario(
            nombre=data.nombre,
            correo=data.correo.lower(),
            password=hash_password(data.password),
            rol=role.name,
            role_id=role.id,
            activo=data.activo,
        )
        self.db.add(usuario)
        self.db.commit()
        return self.get(usuario.id)

    def update(self, user_id: int, data: UserUpdate) -> Usuario:
        usuario = self.get(user_id)
        changes = data.model_dump(exclude_unset=True)

        if "correo" in changes:
            correo = str(changes["correo"]).lower()
            existing = self.db.scalar(
                select(Usuario).where(
                    func.lower(Usuario.correo) == correo,
                    Usuario.id != user_id,
                )
            )
            if existing:
                raise ConflictException("Ya existe un usuario con ese correo.")
            usuario.correo = correo

        if "nombre" in changes:
            usuario.nombre = changes["nombre"]
        if changes.get("activo") is True and not usuario.activo:
            from app.modules.commercial_experience.service import CommercialExperienceService
            try:
                CommercialExperienceService(self.db).ensure_user_capacity()
            except ValueError as exc:
                raise ConflictException(str(exc)) from exc
        if "activo" in changes:
            usuario.activo = changes["activo"]
        if changes.get("password"):
            usuario.password = hash_password(changes["password"])
        if changes.get("role_code"):
            role = self._get_role(changes["role_code"])
            usuario.role_id = role.id
            usuario.rol = role.name

        self.db.commit()
        return self.get(usuario.id)
