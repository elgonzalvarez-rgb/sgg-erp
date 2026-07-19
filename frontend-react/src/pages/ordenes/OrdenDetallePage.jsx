import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
  Snackbar,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import DeleteIcon from "@mui/icons-material/Delete";
import EngineeringIcon from "@mui/icons-material/Engineering";
import AddIcon from "@mui/icons-material/Add";
import SaveIcon from "@mui/icons-material/Save";
import SyncAltIcon from "@mui/icons-material/SyncAlt";
import LockIcon from "@mui/icons-material/Lock";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import { useNavigate, useParams } from "react-router-dom";
import {
  actualizarDescuento,
  actualizarDiagnostico,
  agregarManoObra,
  agregarRepuesto,
  asignarMecanico,
  cambiarEstadoOrden,
  eliminarManoObra,
  eliminarRepuesto,
  listarMecanicos,
  obtenerOrdenTrabajo,
  obtenerTransicionesOrden,
} from "../../api/workOrdersApi";
import { crearCotizacion, listarCotizaciones } from "../../api/quotesApi";
import WorkExecutionPanel from "./WorkExecutionPanel";
import InventoryConsumptionPanel from "./InventoryConsumptionPanel";
import OrdenTimeline from "../../components/ordenes/OrdenTimeline";
import ReceptionPhotosPanel from "./ReceptionPhotosPanel";
import TechnicalClosurePanel from "./TechnicalClosurePanel";
import FinancialClosurePanel from "./FinancialClosurePanel";
import { useAuth } from "../../context/AuthContext";


function msg(error, fallback) {
  const value = error?.response?.data?.error?.message || error?.response?.data?.detail;
  return typeof value === "string" ? value : fallback;
}

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

const clean = (value) => String(value ?? "").trim();

export default function OrdenDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { usuario } = useAuth();
  const isMechanic = usuario?.role?.code === "TECNICO";
  const [ot, setOt] = useState(null);
  const [transitionData, setTransitionData] = useState(null);
  const [mecanicos, setMecanicos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [mechanicOpen, setMechanicOpen] = useState(false);
  const [statusOpen, setStatusOpen] = useState(false);
  const [laborOpen, setLaborOpen] = useState(false);
  const [partOpen, setPartOpen] = useState(false);
  const [mechanicId, setMechanicId] = useState("");
  const [nextStatus, setNextStatus] = useState("");
  const [mechanicComment, setMechanicComment] = useState("");
  const [statusComment, setStatusComment] = useState("");
  const [diagnosis, setDiagnosis] = useState("");
  const [observations, setObservations] = useState("");
  const [discount, setDiscount] = useState(0);
  const [labor, setLabor] = useState({ mecanico_id: "", descripcion: "", horas: 1, valor_hora: 0 });
  const [part, setPart] = useState({ descripcion: "", cantidad: 1, precio: 0 });
  const [notice, setNotice] = useState({ open: false, severity: "success", message: "" });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [data, mechanics, transitionInfo] = await Promise.all([
        obtenerOrdenTrabajo(id),
        isMechanic ? Promise.resolve([]) : listarMecanicos(),
        obtenerTransicionesOrden(id),
      ]);
      setOt(data);
      setMecanicos(mechanics);
      setTransitionData(transitionInfo);
      setMechanicId(data.mecanico?.id || "");
      setDiagnosis(data.diagnostico || "");
      setObservations(data.observaciones || "");
      setDiscount(data.descuento || 0);
      setLabor((current) => ({ ...current, mecanico_id: data.mecanico?.id || mechanics[0]?.id || "" }));
    } catch (error) {
      setNotice({ open: true, severity: "error", message: msg(error, "No fue posible cargar la OT.") });
    } finally {
      setLoading(false);
    }
  }, [id, isMechanic]);

  useEffect(() => {
    load();
  }, [load]);

  const transitions = useMemo(
    () => transitionData?.allowed_statuses || [],
    [transitionData],
  );

  const isEditable = transitionData?.editable !== false;
  const isTerminal = transitionData?.terminal === true;
  const isInternal = ot?.modalidad_operacion === "MANTENIMIENTO_ACTIVO_PROPIO";

  const diagnosisDirty = useMemo(() => {
    if (!ot) return false;

    return (
      clean(diagnosis) !== clean(ot.diagnostico)
      || clean(observations) !== clean(ot.observaciones)
    );
  }, [diagnosis, observations, ot]);

  async function action(fn, success) {
    setSaving(true);
    try {
      const updated = await fn();
      setOt(updated);
      setMechanicId(updated.mecanico?.id || "");
      setDiagnosis(updated.diagnostico || "");
      setObservations(updated.observaciones || "");
      setDiscount(updated.descuento || 0);
      const transitionInfo = await obtenerTransicionesOrden(id);
      setTransitionData(transitionInfo);
      setNotice({
        open: true,
        severity: "success",
        message: success,
      });
      return true;
    } catch (error) {
      setNotice({ open: true, severity: "error", message: msg(error, "No fue posible completar la operación.") });
      return false;
    } finally {
      setSaving(false);
    }
  }

  async function openOrCreateQuote() {
    setSaving(true);
    try {
      const existing = await listarCotizaciones({ orden_id: Number(id) });
      if (existing.length) {
        navigate(`/cotizaciones/${existing[0].id}`);
        return;
      }

      const created = await crearCotizacion({
        orden_id: Number(id),
        copiar_desde_ot: true,
      });
      navigate(`/cotizaciones/${created.id}`);
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message: msg(error, "No fue posible crear la cotización."),
      });
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <Stack sx={{ minHeight: "55vh", alignItems: "center", justifyContent: "center" }}>
        <CircularProgress />
      </Stack>
    );
  }

  if (!ot) return <Alert severity="error">Orden de trabajo no encontrada.</Alert>;

  return (
    <Box sx={{ minWidth: 0 }}>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate(isMechanic ? "/mi-trabajo" : "/ot")} sx={{ mb: 2 }}>
        {isMechanic ? "Volver a mi trabajo" : "Volver a órdenes"}
      </Button>

      <Stack sx={{ flexDirection: { xs: "column", md: "row" }, justifyContent: "space-between", gap: 2, mb: 3 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>{ot.numero_ot}</Typography>
          <Typography color="text.secondary">
            {ot.cliente?.nombre} · {ot.vehiculo?.patente} · {ot.vehiculo?.marca} {ot.vehiculo?.modelo}
          </Typography>
        </Box>
        <Stack sx={{ flexDirection: "row", flexWrap: "wrap", gap: 1 }}>
          <Chip color="info" label={ot.estado} />
          <Chip variant="outlined" label={ot.prioridad} />
          {isInternal && (
            <Chip color="success" label="Activo propio · Sin cobro" />
          )}
          {!isInternal && !isMechanic && <Button
            variant="outlined"
            startIcon={<EngineeringIcon />}
            disabled={!isEditable}
            onClick={() => {
              setMechanicId(ot.mecanico?.id || "");
              setMechanicComment("");
              setMechanicOpen(true);
            }}
          >
            {ot.mecanico ? "Reasignar mecánico" : "Asignar mecánico"}
          </Button>}
          {!isMechanic && !isInternal && <Button
            variant="outlined"
            startIcon={<RequestQuoteIcon />}
            disabled={saving || !clean(ot.diagnostico)}
            onClick={openOrCreateQuote}
          >
            Cotización
          </Button>}
          {!isMechanic && <Button
            variant="contained"
            startIcon={<SyncAltIcon />}
            disabled={!transitions.length || !isEditable}
            onClick={() => setStatusOpen(true)}
          >
            Cambiar estado
          </Button>}
        </Stack>
      </Stack>

      {isInternal && (
        <Alert severity="info" sx={{ mb: 2 }}>
          Flujo interno Ecoser: esta OT documenta mantenimiento de un activo propio. No genera cotización, cobro ni facturación; los repuestos se registran como consumo interno.
        </Alert>
      )}

      <OrdenTimeline order={ot} />

      <ReceptionPhotosPanel
        receptionId={ot.recepcion_id}
        editable={isEditable}
      />

      <TechnicalClosurePanel workOrderId={id} receptionId={ot.recepcion_id} role={usuario?.role?.code} onChanged={load} />

      {!isInternal && <FinancialClosurePanel workOrderId={id} role={usuario?.role?.code} onChanged={load} />}

      <InventoryConsumptionPanel
        workOrderId={id}
        editable={isEditable}
        onChanged={load}
      />

      <WorkExecutionPanel
        workOrderId={id}
        mechanicAssigned={Boolean(ot.mecanico?.id)}
        editable={isEditable}
        onChanged={load}
      />

      {isTerminal && (
        <Alert
          severity={ot.estado === "Entregada" ? "success" : "warning"}
          icon={<LockIcon />}
          sx={{ mb: 2 }}
        >
          Esta OT está en estado terminal <strong>{ot.estado}</strong> y es de solo lectura.
        </Alert>
      )}

      <Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", xl: "2fr 1fr" }, gap: 2 }}>
        <Stack sx={{ gap: 2 }}>
          <Card>
            <CardContent>
              <Typography variant="h6">Información operativa</Typography>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(2,1fr)" }, gap: 2 }}>
                <Box><Typography color="text.secondary">Descripción de falla</Typography><Typography>{ot.descripcion || "—"}</Typography></Box>
                <Box><Typography color="text.secondary">Técnico asignado</Typography><Typography>{ot.mecanico?.nombre || "Sin asignar"}</Typography></Box>
                <Box><Typography color="text.secondary">Kilometraje</Typography><Typography>{Number(ot.kilometraje || 0).toLocaleString("es-CL")} km</Typography></Box>
                <Box><Typography color="text.secondary">Ingreso</Typography><Typography>{new Date(ot.fecha_ingreso).toLocaleString("es-CL")}</Typography></Box>
              </Stack>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography variant="h6">Diagnóstico técnico</Typography>
              <Divider sx={{ my: 2 }} />
              <TextField disabled={!isEditable} fullWidth multiline minRows={5} label="Diagnóstico" value={diagnosis} onChange={(e) => setDiagnosis(e.target.value)} sx={{ mb: 2 }} />
              <TextField disabled={!isEditable} fullWidth multiline minRows={3} label="Observaciones" value={observations} onChange={(e) => setObservations(e.target.value)} />
              <Stack sx={{ alignItems: "flex-end", mt: 2 }}>
                <Button
                  variant="contained"
                  startIcon={
                    saving
                      ? <CircularProgress size={18} color="inherit" />
                      : <SaveIcon />
                  }
                  disabled={
                    saving
                    || clean(diagnosis).length < 3
                    || !diagnosisDirty
                    || !isEditable
                  }
                  onClick={() => action(
                    () => actualizarDiagnostico(id, {
                      diagnostico: clean(diagnosis),
                      observaciones: clean(observations) || null,
                    }),
                    "Diagnóstico e historial actualizados.",
                  )}
                >
                  Guardar diagnóstico
                </Button>
              </Stack>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Stack sx={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 2 }}>
                <Typography variant="h6">Mano de obra</Typography>
                <Button disabled={!isEditable} startIcon={<AddIcon />} onClick={() => setLaborOpen(true)}>Agregar</Button>
              </Stack>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ gap: 1.5 }}>
                {ot.mano_obra?.length ? ot.mano_obra.map((item) => (
                  <Stack key={item.id} sx={{ flexDirection: { xs: "column", sm: "row" }, justifyContent: "space-between", gap: 1, borderBottom: "1px solid", borderColor: "divider", pb: 1.5 }}>
                    <Box>
                      <Typography sx={{ fontWeight: 600 }}>{item.descripcion}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {item.mecanico?.nombre} · {item.horas} h{isInternal ? " · Registro técnico" : ` × ${money(item.valor_hora)}`}
                      </Typography>
                    </Box>
                    <Stack sx={{ flexDirection: "row", alignItems: "center", gap: 1 }}>
                      {!isInternal && <Typography sx={{ fontWeight: 700 }}>{money(item.subtotal)}</Typography>}
                      <IconButton disabled={!isEditable} color="error" onClick={() => action(() => eliminarManoObra(id, item.id), "Mano de obra eliminada.")}><DeleteIcon /></IconButton>
                    </Stack>
                  </Stack>
                )) : <Alert severity="info">No hay mano de obra registrada.</Alert>}
              </Stack>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Stack sx={{ flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 2 }}>
                <Typography variant="h6">Repuestos y materiales</Typography>
                <Button disabled={!isEditable} startIcon={<AddIcon />} onClick={() => setPartOpen(true)}>Agregar</Button>
              </Stack>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ gap: 1.5 }}>
                {ot.repuestos?.length ? ot.repuestos.map((item) => (
                  <Stack key={item.id} sx={{ flexDirection: { xs: "column", sm: "row" }, justifyContent: "space-between", gap: 1, borderBottom: "1px solid", borderColor: "divider", pb: 1.5 }}>
                    <Box>
                      <Typography sx={{ fontWeight: 600 }}>{item.descripcion || "Repuesto"}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {item.cantidad} unidad(es){isInternal ? " · Consumo interno" : ` × ${money(item.precio)}`}
                      </Typography>
                    </Box>
                    <Stack sx={{ flexDirection: "row", alignItems: "center", gap: 1 }}>
                      {!isInternal && <Typography sx={{ fontWeight: 700 }}>{money(item.total)}</Typography>}
                      <IconButton disabled={!isEditable} color="error" onClick={() => action(() => eliminarRepuesto(id, item.id), "Repuesto eliminado.")}><DeleteIcon /></IconButton>
                    </Stack>
                  </Stack>
                )) : <Alert severity="info">No hay repuestos registrados.</Alert>}
              </Stack>
            </CardContent>
          </Card>
        </Stack>

        <Stack sx={{ gap: 2 }}>
          <Card>
            <CardContent>
              <Typography variant="h6">Flujo de la OT</Typography>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ gap: 1.5 }}>
                <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center", }}>
                  <Typography color="text.secondary">Estado actual</Typography>
                  <Chip color={isTerminal ? "default" : "primary"} label={ot.estado} />
                </Stack>

                {transitions.length ? (
                  <>
                    <Typography variant="body2" color="text.secondary">
                      Próximos estados permitidos
                    </Typography>
                    {transitions.map((status) => {
                      const missing = transitionData?.requirements?.[status] || [];
                      return (
                        <Box
                          key={status}
                          sx={{
                            border: "1px solid",
                            borderColor: "divider",
                            borderRadius: 1,
                            p: 1.5,
                          }}
                        >
                          <Stack direction="row" gap={1} sx={{ alignItems: "center", }}>
                            <CheckCircleIcon
                              fontSize="small"
                              color={missing.length ? "disabled" : "success"}
                            />
                            <Typography sx={{ fontWeight: 600 }}>{status}</Typography>
                          </Stack>
                          {missing.map((item) => (
                            <Typography
                              key={item}
                              variant="caption"
                              color="warning.main"
                              display="block"
                              sx={{ mt: 0.5 }}
                            >
                              • {item}
                            </Typography>
                          ))}
                        </Box>
                      );
                    })}
                  </>
                ) : (
                  <Alert severity="info">
                    No existen transiciones disponibles desde este estado.
                  </Alert>
                )}
              </Stack>
            </CardContent>
          </Card>

          {!isInternal && <Card>
            <CardContent>
              <Typography variant="h6">Resumen económico</Typography>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ gap: 1 }}>
                <Stack direction="row" sx={{ justifyContent: "space-between", }}><Typography>Subtotal</Typography><Typography>{money(ot.subtotal)}</Typography></Stack>
                <TextField disabled={!isEditable} fullWidth type="number" label="Descuento" value={discount} onChange={(e) => setDiscount(e.target.value)} sx={{ my: 1 }} />
                <Button variant="outlined" disabled={saving || !isEditable} onClick={() => action(() => actualizarDescuento(id, Number(discount || 0)), "Descuento actualizado.")}>Aplicar descuento</Button>
                <Stack direction="row" sx={{ justifyContent: "space-between", }}><Typography>IVA</Typography><Typography>{money(ot.iva)}</Typography></Stack>
                <Divider />
                <Stack direction="row" sx={{ justifyContent: "space-between", }}><Typography variant="h6">Total</Typography><Typography variant="h6">{money(ot.total)}</Typography></Stack>
              </Stack>
            </CardContent>
          </Card>}

          <Card>
            <CardContent>
              <Typography variant="h6">Historial</Typography>
              <Divider sx={{ my: 2 }} />
              <Stack sx={{ gap: 2 }}>
                {ot.historial?.length ? [...ot.historial].sort((a, b) => new Date(b.fecha) - new Date(a.fecha)).map((h) => (
                  <Box key={h.id} sx={{ borderLeft: "3px solid", borderColor: "primary.main", pl: 2 }}>
                    <Typography sx={{ fontWeight: 600 }}>
                      {h.accion
                        .replaceAll("_", " ")
                        .toLocaleLowerCase("es-CL")
                        .replace(/^./, (letter) => letter.toUpperCase())}
                    </Typography>
                    <Typography variant="body2">{h.estado_anterior && h.estado_nuevo ? `${h.estado_anterior} → ${h.estado_nuevo}` : h.comentario || "Sin comentario"}</Typography>
                    <Typography variant="caption" color="text.secondary">{new Date(h.fecha).toLocaleString("es-CL")} · {h.usuario?.nombre || "Sistema"}</Typography>
                  </Box>
                )) : <Alert severity="info">Aún no hay eventos registrados.</Alert>}
              </Stack>
            </CardContent>
          </Card>
        </Stack>
      </Stack>

      <Dialog open={mechanicOpen} onClose={() => setMechanicOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>{ot.mecanico ? "Reasignar mecánico" : "Asignar mecánico"}</DialogTitle>
        <DialogContent>
          <FormControl fullWidth sx={{ mt: 1 }}><InputLabel>Mecánico</InputLabel><Select label="Mecánico" value={mechanicId} onChange={(e) => setMechanicId(e.target.value)}><MenuItem value="">Sin asignar</MenuItem>{mecanicos.map((m) => <MenuItem key={m.id} value={m.id}>{m.nombre} · {m.correo}</MenuItem>)}</Select></FormControl>
          <TextField fullWidth multiline minRows={2} label="Comentario" value={mechanicComment} onChange={(e) => setMechanicComment(e.target.value)} sx={{ mt: 2 }} />
        </DialogContent>
        <DialogActions><Button onClick={() => setMechanicOpen(false)}>Cancelar</Button><Button variant="contained" disabled={saving} onClick={async () => {
          const ok = await action(
            () => asignarMecanico(id, {
              mecanico_id: mechanicId ? Number(mechanicId) : null,
              comentario: clean(mechanicComment) || null,
            }),
            mechanicId
              ? "Mecánico asignado e historial actualizado."
              : "Asignación removida e historial actualizado.",
          );

          if (ok) {
            setMechanicOpen(false);
            setMechanicComment("");
          }
        }}>Guardar</Button></DialogActions>
      </Dialog>

      <Dialog open={statusOpen} onClose={() => setStatusOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>Cambiar estado</DialogTitle>
        <DialogContent>
          <FormControl fullWidth sx={{ mt: 1 }}>
            <InputLabel>Nuevo estado</InputLabel>
            <Select
              label="Nuevo estado"
              value={nextStatus}
              onChange={(e) => setNextStatus(e.target.value)}
            >
              {transitions.map((status) => (
                <MenuItem key={status} value={status}>
                  {status}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          {nextStatus && (transitionData?.requirements?.[nextStatus] || []).length > 0 && (
            <Alert severity="warning" sx={{ mt: 2 }}>
              {(transitionData?.requirements?.[nextStatus] || []).map((item) => (
                <Typography key={item} variant="body2">• {item}</Typography>
              ))}
            </Alert>
          )}

          <TextField
            fullWidth
            multiline
            minRows={3}
            required={transitionData?.comment_required_statuses?.includes(nextStatus)}
            label={
              transitionData?.comment_required_statuses?.includes(nextStatus)
                ? "Comentario obligatorio"
                : "Comentario del cambio"
            }
            value={statusComment}
            onChange={(e) => setStatusComment(e.target.value)}
            sx={{ mt: 2 }}
          />
        </DialogContent>
        <DialogActions><Button onClick={() => setStatusOpen(false)}>Cancelar</Button><Button variant="contained" disabled={
          saving
          || !nextStatus
          || (transitionData?.requirements?.[nextStatus] || []).length > 0
          || (
            transitionData?.comment_required_statuses?.includes(nextStatus)
            && clean(statusComment).length < 5
          )
        } onClick={async () => {
          const ok = await action(
            () => cambiarEstadoOrden(id, {
              estado: nextStatus,
              comentario: clean(statusComment) || null,
            }),
            "Estado actualizado.",
          );

          if (ok) {
            setStatusOpen(false);
            setNextStatus("");
            setStatusComment("");
          }
        }}>Cambiar estado</Button></DialogActions>
      </Dialog>

      <Dialog open={laborOpen} onClose={() => setLaborOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>Agregar mano de obra</DialogTitle>
        <DialogContent><Stack sx={{ gap: 2, mt: 1 }}><FormControl fullWidth><InputLabel>Mecánico</InputLabel><Select label="Mecánico" value={labor.mecanico_id} onChange={(e) => setLabor((v) => ({ ...v, mecanico_id: e.target.value }))}>{mecanicos.map((m) => <MenuItem key={m.id} value={m.id}>{m.nombre}</MenuItem>)}</Select></FormControl><TextField label="Trabajo realizado" value={labor.descripcion} onChange={(e) => setLabor((v) => ({ ...v, descripcion: e.target.value }))} /><TextField type="number" label="Horas" value={labor.horas} onChange={(e) => setLabor((v) => ({ ...v, horas: e.target.value }))} />{!isInternal && <TextField type="number" label="Valor por hora" value={labor.valor_hora} onChange={(e) => setLabor((v) => ({ ...v, valor_hora: e.target.value }))} />}</Stack></DialogContent>
        <DialogActions><Button onClick={() => setLaborOpen(false)}>Cancelar</Button><Button variant="contained" disabled={saving || !labor.mecanico_id || labor.descripcion.trim().length < 3} onClick={async () => { if (await action(() => agregarManoObra(id, { mecanico_id: Number(labor.mecanico_id), descripcion: labor.descripcion, horas: Number(labor.horas), valor_hora: Number(labor.valor_hora) }), "Mano de obra agregada.")) { setLaborOpen(false); setLabor((v) => ({ ...v, descripcion: "", horas: 1, valor_hora: 0 })); } }}>Agregar</Button></DialogActions>
      </Dialog>

      <Dialog open={partOpen} onClose={() => setPartOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>Agregar repuesto</DialogTitle>
        <DialogContent><Stack sx={{ gap: 2, mt: 1 }}><TextField label="Descripción" value={part.descripcion} onChange={(e) => setPart((v) => ({ ...v, descripcion: e.target.value }))} /><TextField type="number" label="Cantidad" value={part.cantidad} onChange={(e) => setPart((v) => ({ ...v, cantidad: e.target.value }))} />{!isInternal && <TextField type="number" label="Precio unitario" value={part.precio} onChange={(e) => setPart((v) => ({ ...v, precio: e.target.value }))} />}</Stack></DialogContent>
        <DialogActions><Button onClick={() => setPartOpen(false)}>Cancelar</Button><Button variant="contained" disabled={saving || part.descripcion.trim().length < 2} onClick={async () => { if (await action(() => agregarRepuesto(id, { descripcion: part.descripcion, cantidad: Number(part.cantidad), precio: Number(part.precio) }), "Repuesto agregado.")) { setPartOpen(false); setPart({ descripcion: "", cantidad: 1, precio: 0 }); } }}>Agregar</Button></DialogActions>
      </Dialog>

      <Snackbar open={notice.open} autoHideDuration={5000} onClose={() => setNotice((v) => ({ ...v, open: false }))}>
        <Alert variant="filled" severity={notice.severity}>{String(notice.message)}</Alert>
      </Snackbar>
    </Box>
  );
}
