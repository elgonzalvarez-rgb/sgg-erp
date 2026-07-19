import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Card, CardContent, Chip, Divider, MenuItem, Stack, TextField, Typography } from "@mui/material";
import InventoryIcon from "@mui/icons-material/Inventory";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import { agregarRepuesto } from "../../api/workOrdersApi";
import { liberarReserva, listarReservasOT, reservarInventario, solicitarCompraFaltante } from "../../api/inventoryIntegrationApi";
import { obtenerRepuestos } from "../../services/inventarioApi";
import { useAuth } from "../../context/AuthContext";

const errorMessage = (error) => error?.response?.data?.error?.message || error?.response?.data?.detail || "No fue posible completar la operación.";

export default function InventoryConsumptionPanel({ workOrderId, editable, onChanged }) {
  const { usuario } = useAuth();
  const canRequest = ["ADMIN", "SUPERVISOR"].includes(usuario?.role?.code);
  const [items, setItems] = useState([]);
  const [reservations, setReservations] = useState([]);
  const [id, setId] = useState("");
  const [qty, setQty] = useState(1);
  const [notice, setNotice] = useState(null);
  const [busy, setBusy] = useState(false);
  const selected = useMemo(() => items.find((item) => String(item.id) === String(id)), [items, id]);
  const activeReservations = reservations.filter((item) => item.status === "RESERVED");
  const available = Math.max(Number(selected?.stock || 0) - Number(selected?.reserved || 0), 0);

  async function load() {
    const [parts, reserved] = await Promise.all([obtenerRepuestos(), listarReservasOT(workOrderId)]);
    setItems(Array.isArray(parts) ? parts : parts?.items || []);
    setReservations(Array.isArray(reserved) ? reserved : []);
  }
  useEffect(() => { load().catch(() => { setItems([]); setReservations([]); }); }, [workOrderId]);

  async function run(action, ok) {
    setBusy(true);
    try {
      await action();
      setNotice({ severity: "success", message: ok });
      await load();
      await onChanged?.();
    } catch (error) { setNotice({ severity: "error", message: errorMessage(error) }); }
    finally { setBusy(false); }
  }

  async function reserve() {
    await run(() => reservarInventario(workOrderId, Number(id), Number(qty)), "Stock reservado para esta OT.");
  }
  async function consume(reservation) {
    const item = items.find((part) => Number(part.id) === Number(reservation.spare_part_id));
    await run(() => agregarRepuesto(workOrderId, {
      reservation_id: reservation.id,
      descripcion: item?.nombre || reservation.spare_part_name || "Repuesto reservado",
      cantidad: Number(reservation.quantity),
      precio: Number(item?.precio || 0),
    }), "Reserva consumida y trazabilidad registrada en la OT.");
  }
  async function requestPurchase() {
    await run(() => solicitarCompraFaltante(workOrderId, {
      spare_part_id: Number(id), quantity: Number(qty), priority: "ALTA", notes: "Generada desde la OT por falta de stock.",
    }), "Solicitud de compra creada y vinculada a la OT.");
  }

  return <Card sx={{ mb: 2 }}><CardContent>
    <Stack direction="row" gap={1} mb={2} sx={{ alignItems: "center" }}><InventoryIcon color="primary"/><Typography variant="h6">Inventario conectado a la OT</Typography></Stack>
    <Stack direction={{ xs: "column", md: "row" }} gap={2}>
      <TextField select fullWidth label="Repuesto" value={id} onChange={(event) => setId(event.target.value)} disabled={!editable || busy}>
        {items.map((item) => <MenuItem key={item.id} value={item.id}>{item.codigo} · {item.nombre} · stock {item.stock}</MenuItem>)}
      </TextField>
      <TextField type="number" label="Cantidad" value={qty} onChange={(event) => setQty(event.target.value)} sx={{ width: { md: 160 } }} disabled={!editable || busy}/>
      <Button variant="contained" disabled={!editable || busy || !selected || Number(qty) <= 0 || Number(qty) > available} onClick={reserve}>Reservar</Button>
      {canRequest && selected && Number(qty) > available && <Button color="warning" variant="outlined" startIcon={<ShoppingCartCheckoutIcon/>} disabled={busy} onClick={requestPurchase}>Solicitar compra</Button>}
    </Stack>
    {selected && <Typography variant="caption" color={Number(qty) > available ? "warning.main" : "text.secondary"}>Disponible estimado: {available}. La OT primero reserva y solo descuenta al consumir.</Typography>}
    {notice && <Alert severity={notice.severity} sx={{ mt: 2 }} onClose={() => setNotice(null)}>{notice.message}</Alert>}
    <Divider sx={{ my: 2 }}/>
    <Typography sx={{ fontWeight: 700, mb: 1 }}>Reservas activas</Typography>
    {activeReservations.length ? <Stack gap={1}>{activeReservations.map((reservation) => <Stack key={reservation.id} direction={{ xs: "column", sm: "row" }} gap={1} sx={{ alignItems: { sm: "center" }, justifyContent: "space-between", border: "1px solid", borderColor: "divider", borderRadius: 1, p: 1.5 }}>
      <Stack direction="row" gap={1}><Chip size="small" label={`Reserva #${reservation.id}`}/><Typography>{reservation.spare_part_name || `Repuesto ${reservation.spare_part_id}`} · {reservation.quantity} unidad(es)</Typography></Stack>
      <Stack direction="row" gap={1}><Button disabled={!editable || busy} onClick={() => consume(reservation)}>Consumir en OT</Button><Button color="warning" disabled={!editable || busy} onClick={() => run(() => liberarReserva(reservation.id), "Reserva liberada sin descontar stock.")}>Liberar</Button></Stack>
    </Stack>)}</Stack> : <Alert severity="info">No hay reservas activas para esta OT.</Alert>}
  </CardContent></Card>;
}
