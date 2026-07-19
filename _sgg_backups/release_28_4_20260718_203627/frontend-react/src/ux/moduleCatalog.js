import AccountBalanceIcon from "@mui/icons-material/AccountBalance";
import AccountBalanceWalletIcon from "@mui/icons-material/AccountBalanceWallet";
import AssessmentIcon from "@mui/icons-material/Assessment";
import AssignmentIcon from "@mui/icons-material/Assignment";
import CalendarMonthIcon from "@mui/icons-material/CalendarMonth";
import DashboardCustomizeIcon from "@mui/icons-material/DashboardCustomize";
import DashboardIcon from "@mui/icons-material/Dashboard";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import InventoryIcon from "@mui/icons-material/Inventory";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ManageAccountsIcon from "@mui/icons-material/ManageAccounts";
import MenuBookIcon from "@mui/icons-material/MenuBook";
import PeopleIcon from "@mui/icons-material/People";
import PlaylistAddCheckIcon from "@mui/icons-material/PlaylistAddCheck";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import SavingsIcon from "@mui/icons-material/Savings";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import SyncAltIcon from "@mui/icons-material/SyncAlt";
import TimelineIcon from "@mui/icons-material/Timeline";
import UploadFileIcon from "@mui/icons-material/UploadFile";


export const MODULE_CATALOG = [
  {
    id: "dashboard",
    title: "Panel ejecutivo",
    shortTitle: "Dashboard",
    description:
      "Indicadores generales y accesos prioritarios.",
    route: "/",
    group: "Operación",
    permission: "dashboard.view",
    icon: DashboardIcon,
    keywords: [
      "inicio",
      "panel",
      "indicadores",
      "kpi",
    ],
  },

  {
    id: "agenda",
    title: "Programación del taller",
    shortTitle: "Programación",
    description:
      "Agenda, mecánicos, bahías, elevadores y capacidad operativa.",
    route: "/agenda",
    group: "Operación",
    permission: "receptions.view",
    icon: CalendarMonthIcon,
    keywords: [
      "calendario",
      "agenda",
      "recepción",
      "entrega",
      "mantención",
      "recordatorio",
    ],
  },
  {
    id: "reception",
    title: "Recepción inteligente",
    shortTitle: "Recepción",
    description:
      "Ingreso de vehículos, inspección y creación de OT.",
    route: "/recepcion",
    group: "Operación",
    permission: "receptions.view",
    icon: FactCheckIcon,
    keywords: [
      "ingreso",
      "checklist",
      "vehículo",
      "taller",
    ],
  },
  {
    id: "work-orders",
    title: "Órdenes de trabajo",
    shortTitle: "Órdenes",
    description:
      "Diagnóstico, ejecución y control del trabajo técnico.",
    route: "/ot",
    group: "Operación",
    permission: "work_orders.view",
    icon: AssignmentIcon,
    keywords: [
      "ot",
      "reparación",
      "mecánico",
      "diagnóstico",
    ],
  },
  {
    id: "quotes",
    title: "Cotizaciones",
    shortTitle: "Cotizaciones",
    description:
      "Presupuestos técnicos y aprobación de trabajos.",
    route: "/cotizaciones",
    group: "Operación",
    permission: "work_orders.view",
    icon: RequestQuoteIcon,
    keywords: [
      "presupuesto",
      "cliente",
      "aprobar",
    ],
  },
  {
    id: "clients",
    title: "Clientes",
    shortTitle: "Clientes",
    description:
      "Directorio comercial y datos de contacto.",
    route: "/clientes",
    group: "Datos e inventario",
    permission: "clients.view",
    icon: PeopleIcon,
    keywords: [
      "empresa",
      "contacto",
      "rut",
      "propietario",
    ],
  },
  {
    id: "vehicles",
    title: "Vehículos y Equipos",
    shortTitle: "Vehículos y Equipos",
    description:
      "Activos, patentes y antecedentes técnicos.",
    route: "/vehiculos",
    group: "Datos e inventario",
    permission: "vehicles.view",
    icon: DirectionsCarIcon,
    keywords: [
      "patente",
      "camión",
      "auto",
      "flota",
    ],
  },
  {
    id: "inventory",
    title: "Inventario",
    shortTitle: "Inventario",
    description:
      "Repuestos, stock, ubicaciones y movimientos.",
    route: "/inventario",
    group: "Datos e inventario",
    permission: "inventory.view",
    icon: InventoryIcon,
    keywords: [
      "repuesto",
      "stock",
      "bodega",
      "producto",
    ],
  },
  {
    id: "imports",
    title: "Importación de datos",
    shortTitle: "Importar datos",
    description:
      "Carga masiva de información al ERP.",
    route: "/importacion",
    group: "Datos e inventario",
    permission: "inventory.view",
    icon: UploadFileIcon,
    keywords: [
      "excel",
      "plantilla",
      "carga",
      "masivo",
    ],
  },
  {
    id: "purchasing-dashboard",
    title: "Panel de compras",
    shortTitle: "Compras",
    description:
      "Resumen de abastecimiento y compromisos.",
    route: "/compras",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: DashboardCustomizeIcon,
    keywords: [
      "compra",
      "abastecimiento",
      "panel",
    ],
  },
  {
    id: "purchase-requests",
    title: "Solicitudes de compra",
    shortTitle: "Solicitudes",
    description:
      "Necesidades internas pendientes de gestión.",
    route: "/compras/solicitudes",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: PlaylistAddCheckIcon,
    keywords: [
      "solicitud",
      "requerimiento",
      "reposición",
    ],
  },
  {
    id: "purchase-orders",
    title: "Órdenes de compra",
    shortTitle: "Órdenes de compra",
    description:
      "Documentos de compra y seguimiento a proveedores.",
    route: "/compras/ordenes",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: ShoppingCartCheckoutIcon,
    keywords: [
      "orden",
      "proveedor",
      "oc",
    ],
  },
  {
    id: "suppliers",
    title: "Proveedores",
    shortTitle: "Proveedores",
    description:
      "Directorio y condiciones de abastecimiento.",
    route: "/compras/proveedores",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: LocalShippingIcon,
    keywords: [
      "proveedor",
      "contacto",
      "compra",
    ],
  },
  {
    id: "accounts-payable",
    title: "Cuentas por pagar",
    shortTitle: "Cuentas por pagar",
    description:
      "Facturas, vencimientos y obligaciones.",
    route: "/compras/cuentas-por-pagar",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: AccountBalanceWalletIcon,
    keywords: [
      "factura",
      "deuda",
      "vencimiento",
      "pago",
    ],
  },
  {
    id: "payment-schedule",
    title: "Programación de pagos",
    shortTitle: "Pagos",
    description:
      "Agenda financiera de pagos comprometidos.",
    route: "/compras/programacion-pagos",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: EventAvailableIcon,
    keywords: [
      "agenda",
      "pago",
      "fecha",
    ],
  },
  {
    id: "treasury",
    title: "Tesorería",
    shortTitle: "Tesorería",
    description:
      "Disponibilidad, movimientos y posición de caja.",
    route: "/compras/tesoreria",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: AccountBalanceIcon,
    keywords: [
      "caja",
      "banco",
      "saldo",
    ],
  },
  {
    id: "bank-reconciliation",
    title: "Conciliación bancaria",
    shortTitle: "Conciliación bancaria",
    description:
      "Cruce de movimientos bancarios y registros.",
    route: "/compras/conciliacion-bancaria",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: SyncAltIcon,
    keywords: [
      "banco",
      "conciliar",
      "movimiento",
    ],
  },
  {
    id: "purchase-reconciliation",
    title: "Conciliación de compras",
    shortTitle: "Conciliación compras",
    description:
      "Validación entre órdenes, recepciones y facturas.",
    route: "/compras/conciliacion",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: FactCheckIcon,
    keywords: [
      "orden",
      "factura",
      "recepción",
      "cruce",
    ],
  },
  {
    id: "budget",
    title: "Presupuesto",
    shortTitle: "Presupuesto",
    description:
      "Planificación y control de disponibilidad.",
    route: "/compras/presupuesto",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: SavingsIcon,
    keywords: [
      "presupuesto",
      "control",
      "gasto",
    ],
  },
  {
    id: "cash-flow",
    title: "Flujo de caja",
    shortTitle: "Flujo de caja",
    description:
      "Proyección de ingresos, egresos y escenarios.",
    route: "/compras/flujo-caja-proyectado",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: TimelineIcon,
    keywords: [
      "flujo",
      "proyección",
      "caja",
      "escenario",
    ],
  },
  {
    id: "accounting",
    title: "Contabilidad general",
    shortTitle: "Contabilidad",
    description:
      "Plan de cuentas, asientos y saldos contables.",
    route: "/compras/contabilidad",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: MenuBookIcon,
    keywords: [
      "cuenta",
      "asiento",
      "contable",
      "libro",
    ],
  },
  {
    id: "reports",
    title: "Reportes de compras",
    shortTitle: "Reportes",
    description:
      "Análisis y reportabilidad del ciclo de compras.",
    route: "/compras/reportes",
    group: "Compras y finanzas",
    permission: "inventory.view",
    icon: AssessmentIcon,
    keywords: [
      "reporte",
      "informe",
      "análisis",
    ],
  },
  {
    id: "users",
    title: "Usuarios y seguridad",
    shortTitle: "Usuarios",
    description:
      "Accesos, roles y administración del equipo.",
    route: "/usuarios",
    group: "Administración",
    permission: "users.view",
    icon: ManageAccountsIcon,
    keywords: [
      "usuario",
      "rol",
      "permiso",
      "seguridad",
    ],
  },
];


export const DEFAULT_FAVORITE_IDS = [
  "reception",
  "work-orders",
  "inventory",
  "clients",
  "purchasing-dashboard",
];


export function getModuleById(
  moduleId,
) {
  return MODULE_CATALOG.find(
    (module) =>
      module.id === moduleId,
  );
}


export function getModuleByPath(
  pathname,
) {
  return [...MODULE_CATALOG]
    .sort(
      (first, second) =>
        second.route.length -
        first.route.length,
    )
    .find((module) => {
      if (module.route === "/") {
        return pathname === "/";
      }

      return (
        pathname === module.route ||
        pathname.startsWith(
          `${module.route}/`,
        )
      );
    });
}
