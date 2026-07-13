from app.core.ot_states import OTEstados


WORKFLOW_OT = {

    OTEstados.RECEPCION: [

        OTEstados.DIAGNOSTICO,

        OTEstados.CANCELADA,

    ],

    OTEstados.DIAGNOSTICO: [

        OTEstados.ESPERA_APROBACION,

        OTEstados.CANCELADA,

    ],

    OTEstados.ESPERA_APROBACION: [

        OTEstados.APROBADA,

        OTEstados.CANCELADA,

    ],

    OTEstados.APROBADA: [

        OTEstados.EN_REPARACION,

    ],

    OTEstados.EN_REPARACION: [

        OTEstados.CONTROL_CALIDAD,

    ],

    OTEstados.CONTROL_CALIDAD: [

        OTEstados.TERMINADA,

        OTEstados.EN_REPARACION,

    ],

    OTEstados.TERMINADA: [

        OTEstados.ENTREGADA,

    ],

    OTEstados.ENTREGADA: [],

    OTEstados.CANCELADA: [],
}