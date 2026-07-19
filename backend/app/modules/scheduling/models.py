from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.database import Base

class WorkshopResource(Base):
    __tablename__ = "workshop_resources"
    __table_args__ = (UniqueConstraint("resource_type", "code", name="uq_workshop_resource_type_code"),)
    id = Column(Integer, primary_key=True)
    resource_type = Column(String(30), nullable=False, index=True)
    code = Column(String(60), nullable=False)
    name = Column(String(150), nullable=False, index=True)
    capacity_hours = Column(Float, nullable=False, default=8, server_default="8")
    active = Column(Boolean, nullable=False, default=True, server_default="true")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())

class ScheduleEvent(Base):
    __tablename__ = "schedule_events"
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="ck_schedule_event_valid_range"),
        CheckConstraint("estimated_hours > 0", name="ck_schedule_event_positive_hours"),
        UniqueConstraint("client_uid", name="uq_schedule_event_client_uid"),
    )
    id = Column(Integer, primary_key=True)
    client_uid = Column(String(120), nullable=False, index=True)
    title = Column(String(220), nullable=False, index=True)
    event_type = Column(String(30), nullable=False, default="RECORDATORIO", index=True)
    status = Column(String(30), nullable=False, default="PROGRAMADA", index=True)
    start_at = Column(DateTime(timezone=True), nullable=False, index=True)
    end_at = Column(DateTime(timezone=True), nullable=False, index=True)
    estimated_hours = Column(Float, nullable=False, default=1, server_default="1")
    client_id = Column(Integer, ForeignKey("clientes.id", ondelete="SET NULL"), nullable=True, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehiculos.id", ondelete="SET NULL"), nullable=True, index=True)
    reception_id = Column(Integer, ForeignKey("receptions.id", ondelete="SET NULL"), nullable=True, index=True)
    work_order_id = Column(Integer, ForeignKey("ordenes_trabajo.id", ondelete="SET NULL"), nullable=True, index=True)
    mechanic_resource_id = Column(Integer, ForeignKey("workshop_resources.id", ondelete="SET NULL"), nullable=True, index=True)
    bay_resource_id = Column(Integer, ForeignKey("workshop_resources.id", ondelete="SET NULL"), nullable=True, index=True)
    lift_resource_id = Column(Integer, ForeignKey("workshop_resources.id", ondelete="SET NULL"), nullable=True, index=True)
    client_name = Column(String(200), nullable=True)
    vehicle_label = Column(String(120), nullable=True)
    responsible = Column(String(150), nullable=True)
    notes = Column(Text, nullable=True)
    active = Column(Boolean, nullable=False, default=True, server_default="true")
    version = Column(Integer, nullable=False, default=1, server_default="1")
    created_by_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    updated_by_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    mechanic = relationship("WorkshopResource", foreign_keys=[mechanic_resource_id], lazy="joined")
    bay = relationship("WorkshopResource", foreign_keys=[bay_resource_id], lazy="joined")
    lift = relationship("WorkshopResource", foreign_keys=[lift_resource_id], lazy="joined")
    history = relationship("ScheduleEventHistory", back_populates="event", cascade="all, delete-orphan", order_by="ScheduleEventHistory.id")

class ScheduleEventHistory(Base):
    __tablename__ = "schedule_event_history"
    id = Column(Integer, primary_key=True)
    event_id = Column(Integer, ForeignKey("schedule_events.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(50), nullable=False, index=True)
    previous_values = Column(Text, nullable=True)
    new_values = Column(Text, nullable=True)
    reason = Column(String(500), nullable=True)
    user_id = Column(Integer, ForeignKey("usuarios.id", ondelete="RESTRICT"), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now(), index=True)
    event = relationship("ScheduleEvent", back_populates="history")
