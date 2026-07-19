from pydantic import ValidationError

from app.modules.work_orders.schemas import (
    WorkOrderAssignMechanic,
    WorkOrderDiagnosisUpdate,
)


def test_diagnosis_trims_values():
    payload = WorkOrderDiagnosisUpdate(
        diagnostico="  Falla en sistema de partida  ",
        observaciones="  Revisar batería  ",
    )

    assert payload.diagnostico == "Falla en sistema de partida"
    assert payload.observaciones == "Revisar batería"


def test_empty_observations_become_none():
    payload = WorkOrderDiagnosisUpdate(
        diagnostico="Diagnóstico válido",
        observaciones="   ",
    )

    assert payload.observaciones is None


def test_short_diagnosis_is_rejected():
    try:
        WorkOrderDiagnosisUpdate(
            diagnostico=" x ",
            observaciones=None,
        )
    except ValidationError:
        return

    raise AssertionError("Se esperaba ValidationError")


def test_mechanic_comment_is_normalized():
    payload = WorkOrderAssignMechanic(
        mecanico_id=2,
        comentario="  Asignación prioritaria  ",
    )

    assert payload.comentario == "Asignación prioritaria"


def test_blank_mechanic_comment_becomes_none():
    payload = WorkOrderAssignMechanic(
        mecanico_id=None,
        comentario="   ",
    )

    assert payload.comentario is None
