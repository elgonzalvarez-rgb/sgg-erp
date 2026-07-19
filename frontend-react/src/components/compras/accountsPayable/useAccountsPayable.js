import {
  useCallback,
  useEffect,
  useState,
} from "react";

import {
  anularFacturaProveedor,
  crearFacturaProveedor,
  listarFacturasProveedor,
  listarOrdenesCompra,
  listarProveedores,
  obtenerDashboardCuentasPagar,
  registrarPagoProveedor,
} from "../../../services/purchasingApi";

import { errorMessage } from "./utils";


export const EMPTY_INVOICE = {
  folio: "",
  tipo_documento: "FACTURA",
  proveedor_id: "",
  orden_compra_id: "",
  fecha_emision: "",
  fecha_vencimiento: "",
  neto: 0,
  iva: 0,
  total: 0,
  referencia: "",
  observaciones: "",
};

export const EMPTY_PAYMENT = {
  fecha_pago: "",
  monto: 0,
  medio_pago: "TRANSFERENCIA",
  banco: "",
  referencia: "",
  observaciones: "",
};


export default function useAccountsPayable() {
  const [invoices, setInvoices] =
    useState([]);
  const [suppliers, setSuppliers] =
    useState([]);
  const [orders, setOrders] =
    useState([]);
  const [dashboard, setDashboard] =
    useState(null);
  const [loading, setLoading] =
    useState(true);
  const [saving, setSaving] =
    useState(false);
  const [notice, setNotice] =
    useState(null);

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        invoiceData,
        supplierData,
        orderData,
        dashboardData,
      ] = await Promise.all([
        listarFacturasProveedor(),
        listarProveedores({
          active_only: true,
        }),
        listarOrdenesCompra(),
        obtenerDashboardCuentasPagar(),
      ]);

      setInvoices(
        Array.isArray(invoiceData)
          ? invoiceData
          : [],
      );
      setSuppliers(
        Array.isArray(supplierData)
          ? supplierData
          : [],
      );
      setOrders(
        Array.isArray(orderData)
          ? orderData
          : [],
      );
      setDashboard(dashboardData);
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  async function createInvoice(form) {
    setSaving(true);

    try {
      await crearFacturaProveedor({
        folio: form.folio.trim(),
        tipo_documento:
          form.tipo_documento,
        proveedor_id: Number(
          form.proveedor_id,
        ),
        orden_compra_id:
          form.orden_compra_id
            ? Number(
                form.orden_compra_id,
              )
            : null,
        fecha_emision:
          form.fecha_emision,
        fecha_vencimiento:
          form.fecha_vencimiento,
        neto: Number(form.neto),
        iva: Number(form.iva),
        total: Number(form.total),
        referencia:
          form.referencia.trim() ||
          null,
        observaciones:
          form.observaciones.trim() ||
          null,
      });

      setNotice({
        severity: "success",
        message:
          "Factura de proveedor registrada.",
      });
      await load();
      return true;
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
      return false;
    } finally {
      setSaving(false);
    }
  }

  async function registerPayment(
    invoice,
    form,
  ) {
    setSaving(true);

    try {
      await registrarPagoProveedor(
        invoice.id,
        {
          fecha_pago:
            form.fecha_pago || null,
          monto: Number(form.monto),
          medio_pago:
            form.medio_pago,
          banco:
            form.banco.trim() ||
            null,
          referencia:
            form.referencia.trim() ||
            null,
          observaciones:
            form.observaciones.trim() ||
            null,
        },
      );

      setNotice({
        severity: "success",
        message: "Pago registrado.",
      });
      await load();
      return true;
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
      return false;
    } finally {
      setSaving(false);
    }
  }

  async function cancelInvoice(invoice) {
    try {
      await anularFacturaProveedor(
        invoice.id,
      );

      setNotice({
        severity: "success",
        message: "Factura anulada.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    }
  }

  return {
    invoices,
    suppliers,
    orders,
    dashboard,
    loading,
    saving,
    notice,
    setNotice,
    load,
    createInvoice,
    registerPayment,
    cancelInvoice,
  };
}
