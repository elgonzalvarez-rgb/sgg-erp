import { useEffect, useState } from "react";
import { Alert, Button, Card, CardContent, Chip, Divider, Stack, TextField, Typography } from "@mui/material";
import AccountBalanceWalletIcon from "@mui/icons-material/AccountBalanceWallet";
import LockIcon from "@mui/icons-material/Lock";
import LockOpenIcon from "@mui/icons-material/LockOpen";
import {
  cerrarCierreFinanciero,
  guardarCierreFinanciero,
  obtenerCierreFinanciero,
  reabrirCierreFinanciero,
} from "../../api/workOrdersApi";

const money = (value) => Number(value || 0).toLocaleString("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });
const message = (error) => error?.response?.data?.error?.message || error?.response?.data?.detail || "No fue posible completar la operación.";

export default function FinancialClosurePanel({ workOrderId, role, onChanged }) {
  const canManage = ["ADMIN", "SUPERVISOR"].includes(role);
  const [data, setData] = useState(null);
  const [form, setForm] = useState({ monto_pagado: 0, forma_pago: "Transferencia", documento_pago: "", observaciones: "" });
  const [notice, setNotice] = useState(null);
  const [busy, setBusy] = useState(false);

  async function load() {
    try {
      const value = await obtenerCierreFinanciero(workOrderId);
      setData(value);
      setForm({
        monto_pagado: value.monto_pagado || 0,
        forma_pago: value.forma_pago || "Transferencia",
        documento_pago: value.documento_pago || "",
        observaciones: value.observaciones || "",
      });
    } catch (error) {
      setNotice({ severity: "error", text: message(error) });
    }
  }

  useEffect(() => { load(); }, [workOrderId]);

  async function run(action, ok) {
    setBusy(true);
    try {
      const value = await action();
      setData(value);
      setNotice({ severity: "success", text: ok });
      await onChanged?.();
    } catch (error) {
      setNotice({ severity: "error", text: message(error) });
    } finally { setBusy(false); }
  }

  if (!data) return null;
  return <Card sx={{ mb: 2 }}><CardContent>
    <Stack direction={{ xs: "column", sm: "row" }} gap={1} sx={{ justifyContent: "space-between", alignItems: { sm: "center" } }}>
      <Stack direction="row" gap={1} sx={{ alignItems: "center" }}><AccountBalanceWalletIcon color="primary"/><Typography variant="h6">Cierre financiero</Typography></Stack>
      <Chip label={data.estado} color={data.bloqueado ? "success" : data.estado === "PAGO_PARCIAL" ? "warning" : "default"}/>
    </Stack>
    <Divider sx={{ my: 2 }}/>
    <Stack direction={{ xs: "column", md: "row" }} gap={2} sx={{ mb: 2 }}>
      <Typography><b>Total:</b> {money(data.total)}</Typography>
      <Typography><b>Pagado:</b> {money(data.monto_pagado)}</Typography>
      <Typography color={data.saldo > 0 ? "warning.main" : "success.main"}><b>Saldo:</b> {money(data.saldo)}</Typography>
    </Stack>
    {notice && <Alert severity={notice.severity} onClose={() => setNotice(null)} sx={{ mb: 2 }}>{notice.text}</Alert>}
    {canManage && !data.bloqueado && <Stack gap={2}>
      <Stack direction={{ xs: "column", md: "row" }} gap={2}>
        <TextField fullWidth type="number" label="Monto pagado acumulado" value={form.monto_pagado} onChange={(e) => setForm((v) => ({ ...v, monto_pagado: e.target.value }))}/>
        <TextField fullWidth label="Forma de pago" value={form.forma_pago} onChange={(e) => setForm((v) => ({ ...v, forma_pago: e.target.value }))}/>
        <TextField fullWidth label="Comprobante / referencia" value={form.documento_pago} onChange={(e) => setForm((v) => ({ ...v, documento_pago: e.target.value }))}/>
      </Stack>
      <TextField fullWidth multiline minRows={2} label="Observaciones financieras" value={form.observaciones} onChange={(e) => setForm((v) => ({ ...v, observaciones: e.target.value }))}/>
      <Stack direction={{ xs: "column", sm: "row" }} gap={1}>
        <Button variant="outlined" disabled={busy || !String(form.forma_pago).trim()} onClick={() => run(() => guardarCierreFinanciero(workOrderId, { ...form, monto_pagado: Number(form.monto_pagado || 0) }), "Pago registrado y auditado.")}>Guardar pago</Button>
        <Button variant="contained" startIcon={<LockIcon/>} disabled={busy || data.saldo > 0} onClick={() => run(() => cerrarCierreFinanciero(workOrderId), "Cierre financiero aprobado y bloqueado.")}>Cerrar OT financiera</Button>
      </Stack>
    </Stack>}
    {role === "ADMIN" && data.bloqueado && <Button color="warning" startIcon={<LockOpenIcon/>} onClick={() => { const reason = window.prompt("Motivo de reapertura (mínimo 8 caracteres):"); if (reason?.trim().length >= 8) run(() => reabrirCierreFinanciero(workOrderId, reason.trim()), "Cierre financiero reabierto con auditoría."); }}>Reabrir con auditoría</Button>}
  </CardContent></Card>;
}
