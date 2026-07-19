from app.modules.work_orders.schemas import ExecutionComment, TechnicalLogCreate


def test_execution_comment_normalizes_blank():
    assert ExecutionComment(comentario="   ").comentario is None


def test_technical_log_trims_content():
    assert TechnicalLogCreate(comentario="  prueba técnica  ").comentario == "prueba técnica"
