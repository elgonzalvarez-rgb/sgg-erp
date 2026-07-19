from datetime import datetime, timedelta, timezone
from hashlib import sha256
from secrets import token_urlsafe
from uuid import uuid4
from sqlalchemy import select, update
from sqlalchemy.orm import Session
from app.config.settings import settings
from app.core.security import crear_token
from app.modules.security.session_models import SecuritySession


def _hash(value: str) -> str:
    return sha256(value.encode("utf-8")).hexdigest()


class SessionService:
    def __init__(self, db: Session): self.db = db

    def create(self, user_id: int, user_agent: str | None = None, ip: str | None = None) -> tuple[str, str]:
        sid, refresh = str(uuid4()), token_urlsafe(48)
        record = SecuritySession(session_id=sid, user_id=user_id, refresh_hash=_hash(refresh), user_agent=(user_agent or "")[:300] or None, ip_address=(ip or "")[:64] or None, expires_at=datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS))
        self.db.add(record); self.db.commit()
        access = crear_token({"sub":str(user_id),"sid":sid}, token_type="access")
        return access, refresh

    def rotate(self, refresh: str) -> tuple[int, str, str] | None:
        now=datetime.now(timezone.utc)
        record=self.db.scalar(select(SecuritySession).where(SecuritySession.refresh_hash==_hash(refresh),SecuritySession.revoked.is_(False),SecuritySession.expires_at>now).with_for_update())
        if record is None: return None
        new_refresh=token_urlsafe(48); record.refresh_hash=_hash(new_refresh); record.last_used_at=now
        access=crear_token({"sub":str(record.user_id),"sid":record.session_id},token_type="access")
        self.db.commit(); return record.user_id,access,new_refresh

    def active(self, sid: str, user_id: int) -> bool:
        now=datetime.now(timezone.utc)
        return self.db.scalar(select(SecuritySession.id).where(SecuritySession.session_id==sid,SecuritySession.user_id==user_id,SecuritySession.revoked.is_(False),SecuritySession.expires_at>now)) is not None

    def revoke_refresh(self, refresh: str) -> None:
        record=self.db.scalar(select(SecuritySession).where(SecuritySession.refresh_hash==_hash(refresh)))
        if record: record.revoked=True; self.db.commit()

    def revoke_all(self, user_id: int) -> None:
        self.db.execute(update(SecuritySession).where(SecuritySession.user_id==user_id).values(revoked=True)); self.db.commit()
