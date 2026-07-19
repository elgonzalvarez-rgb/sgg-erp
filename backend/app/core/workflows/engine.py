from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, Sequence
from uuid import uuid4

from .events import DomainEvent, EventBus
from .transaction import transactional


@dataclass(slots=True)
class WorkflowContext:
    session: Any
    actor_id: int | None = None
    correlation_id: str = field(default_factory=lambda: str(uuid4()))
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class WorkflowResult:
    success: bool
    correlation_id: str
    data: dict[str, Any]
    completed_steps: tuple[str, ...]
    failed_step: str | None = None


class WorkflowStep(Protocol):
    name: str

    def execute(self, context: WorkflowContext) -> None: ...


class BaseWorkflow:
    """Ejecuta pasos de negocio dentro de una sola transacción."""

    name = "base_workflow"

    def __init__(self, steps: Sequence[WorkflowStep], event_bus: EventBus | None = None) -> None:
        self.steps = tuple(steps)
        self.event_bus = event_bus or EventBus()

    def execute(self, context: WorkflowContext) -> WorkflowResult:
        completed: list[str] = []
        current_step: str | None = None
        try:
            with transactional(context.session):
                for step in self.steps:
                    current_step = step.name
                    step.execute(context)
                    completed.append(step.name)
                self.event_bus.publish(DomainEvent(
                    name=f"{self.name}.completed",
                    payload={"completed_steps": completed, "actor_id": context.actor_id},
                    correlation_id=context.correlation_id,
                ))
            return WorkflowResult(True, context.correlation_id, context.data, tuple(completed))
        except Exception:
            self.event_bus.publish(DomainEvent(
                name=f"{self.name}.failed",
                payload={"completed_steps": completed, "failed_step": current_step, "actor_id": context.actor_id},
                correlation_id=context.correlation_id,
            ))
            raise
