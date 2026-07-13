from app.core.ot_workflow import WORKFLOW_OT

from app.models.historial_ot import HistorialOT


class Workflow:

    @staticmethod
    def cambiar_estado(
        db,
        orden,
        nuevo_estado: str,
        usuario_id: int | None = None,
    ):

        estado_actual = orden.estado

        permitidos = WORKFLOW_OT.get(
            estado_actual,
            [],
        )

        if nuevo_estado not in permitidos:

            raise ValueError(

                f"No se puede pasar desde "

                f"{estado_actual} "

                f"a "

                f"{nuevo_estado}"

            )

        orden.estado = nuevo_estado

        historial = HistorialOT(

            orden_id=orden.id,

            estado=nuevo_estado,

            usuario_id=usuario_id,

            comentario=f"Cambio de estado: {estado_actual} → {nuevo_estado}",

        )

        db.add(historial)