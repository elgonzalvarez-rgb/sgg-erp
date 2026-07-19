# Estándar automático de entregas SGG

Desde Sprint 31, cada paquete deberá:

1. Leer `.sgg_release.json`.
2. Validar que el sprint anterior esté instalado.
3. Crear respaldo antes de modificar archivos.
4. Instalar backend, frontend y migraciones.
5. Ejecutar verificaciones automáticas.
6. Registrar la nueva versión solo si todo finaliza correctamente.
7. Permitir rollback.
8. Detenerse ante incompatibilidades.

## Registro de versión

Cada sprint actualizará:

```json
{
  "product": "SGG ERP",
  "release": "31.0",
  "sprint": 31,
  "status": "installed"
}
```

## Estructura obligatoria

- `instalar_aqui`
- `verificar_aqui`
- `rollback`
- `documentacion`
- `RELEASE_MANIFEST.json`
- `SHA256SUMS.txt`
- `CHANGELOG.md`
