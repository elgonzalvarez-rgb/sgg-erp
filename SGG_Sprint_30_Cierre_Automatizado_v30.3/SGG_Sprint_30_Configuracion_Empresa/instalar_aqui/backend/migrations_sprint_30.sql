BEGIN;

CREATE TABLE IF NOT EXISTS configuracion_empresa (
    id SERIAL PRIMARY KEY,
    razon_social VARCHAR(180) NOT NULL DEFAULT 'Mantenimientos GG SpA',
    nombre_fantasia VARCHAR(180) NOT NULL DEFAULT 'SGG',
    rut VARCHAR(20),
    giro VARCHAR(220),
    direccion VARCHAR(250),
    comuna VARCHAR(120),
    ciudad VARCHAR(120),
    region VARCHAR(120),
    telefono VARCHAR(40),
    correo VARCHAR(180),
    sitio_web VARCHAR(180) DEFAULT 'www.mantenimientosgg.cl',
    logo_url TEXT,
    color_primario VARCHAR(20) NOT NULL DEFAULT '#145DA0',
    moneda VARCHAR(10) NOT NULL DEFAULT 'CLP',
    zona_horaria VARCHAR(80) NOT NULL DEFAULT 'America/Santiago',
    tasa_iva NUMERIC(5,2) NOT NULL DEFAULT 19.00,
    folio_ot_prefijo VARCHAR(20) NOT NULL DEFAULT 'OT',
    folio_recepcion_prefijo VARCHAR(20) NOT NULL DEFAULT 'REC',
    permite_stock_negativo BOOLEAN NOT NULL DEFAULT FALSE,
    exige_evidencia_cierre BOOLEAN NOT NULL DEFAULT TRUE,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sucursales (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE,
    nombre VARCHAR(150) NOT NULL,
    direccion VARCHAR(250),
    comuna VARCHAR(120),
    ciudad VARCHAR(120),
    telefono VARCHAR(40),
    correo VARCHAR(180),
    es_principal BOOLEAN NOT NULL DEFAULT FALSE,
    activa BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    actualizado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO configuracion_empresa (
    razon_social, nombre_fantasia, sitio_web, color_primario, moneda, zona_horaria, tasa_iva
)
SELECT 'Mantenimientos GG SpA', 'SGG', 'www.mantenimientosgg.cl', '#145DA0', 'CLP', 'America/Santiago', 19.00
WHERE NOT EXISTS (SELECT 1 FROM configuracion_empresa);

INSERT INTO sucursales (codigo, nombre, es_principal, activa)
SELECT 'CASA-MATRIZ', 'Casa Matriz', TRUE, TRUE
WHERE NOT EXISTS (SELECT 1 FROM sucursales);

COMMIT;
