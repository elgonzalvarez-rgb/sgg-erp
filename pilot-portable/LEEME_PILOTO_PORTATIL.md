# SGG 27.9 — piloto portátil en PC y celular

Este modo está pensado para trasladar el mismo computador a un taller y utilizar SGG desde el PC y un teléfono. La base PostgreSQL permanece en el computador. Tailscale entrega una conexión HTTPS privada estable aunque cambies entre Wi‑Fi y hotspot.

## Preparación única

1. Instalar Tailscale en Windows desde <https://tailscale.com/download/windows>.
2. Instalar Tailscale en Android o iPhone desde la tienda oficial.
3. Iniciar sesión con la misma cuenta en ambos dispositivos.
4. Ejecutar `INSTALAR_PILOTO.bat`.
5. Ejecutar `INICIAR_PILOTO.bat`.
6. Abrir en el teléfono la dirección HTTPS mostrada por el iniciador.
7. Android: Chrome > Instalar aplicación. iPhone: Safari > Compartir > Agregar a inicio.

## Cada jornada

1. Conectar el PC a Wi‑Fi o al hotspot del celular.
2. Verificar que Tailscale esté conectado en ambos equipos.
3. Ejecutar `INICIAR_PILOTO.bat`.
4. Ejecutar `VERIFICAR_PILOTO.bat`.
5. Probar primero una OT controlada.
6. Al finalizar, ejecutar `RESPALDAR_AHORA.bat`.
7. Ejecutar `DETENER_PILOTO.bat` antes de apagar el computador.

## Seguridad operacional

- No activar Tailscale Funnel: el piloto debe permanecer privado.
- No compartir la cuenta de Tailscale con el taller.
- Utilizar usuarios individuales dentro de SGG.
- Mantener Windows con PIN, antivirus y actualizaciones.
- Desactivar suspensión mientras el piloto esté operativo.
- No abrir manualmente los puertos 5432, 8000, 4173 o 5173 en el router.
- Copiar diariamente `_PILOT_BACKUPS` a otra unidad o almacenamiento.

## Limitaciones

- Si el computador se apaga o pierde Internet, el teléfono no podrá operar.
- El piloto es para un taller y un período controlado.
- La PWA conserva la interfaz, pero las operaciones requieren conexión con el PC.
