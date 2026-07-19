import { lazy, Suspense } from "react";
import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from "react-router-dom";

import Login from "../auth/Login";
import PrivateRoute from "../auth/PrivateRoute";
import PermissionRoute from "../auth/PermissionRoute";
import LeadershipRoute from "../auth/LeadershipRoute";
import MainLayout from "../components/layouts/MainLayout";
import SGGLoadingScreen from "../components/common/SGGLoadingScreen";

/*
 * Usuarios se importa directamente.
 * Esto evita el error de React lazyInitializer
 * que provocaba una pantalla blanca.
 */
import Usuarios from "../pages/Usuarios";

const Dashboard = lazy(() =>
  import("../pages/Dashboard/Dashboard"),
);

const OperationalHome = lazy(() =>
  import("../pages/OperationalHome"),
);

const AgendaPage = lazy(() =>
  import("../pages/agenda/AgendaPage"),
);

const RecepcionPage = lazy(() =>
  import("../pages/recepcion/RecepcionPage"),
);

const IntervencionTecnicaPage = lazy(() =>
  import("../pages/recepcion/IntervencionTecnicaPage"),
);

const OrdenesPage = lazy(() =>
  import("../pages/ordenes/OrdenesPage"),
);

const OrdenDetallePage = lazy(() =>
  import("../pages/ordenes/OrdenDetallePage"),
);

const MiTrabajoPage = lazy(() =>
  import("../pages/ordenes/MiTrabajoPage"),
);
const MiHistorialPage = lazy(() => import("../pages/ordenes/MiHistorialPage"));

const NuevaOT = lazy(() =>
  import("../pages/ot/NuevaOT"),
);

const ClientesPage = lazy(() =>
  import("../pages/clientes/ClientesPage"),
);

const NuevoCliente = lazy(() =>
  import("../pages/clientes/NuevoCliente"),
);

const VehiculosPage = lazy(() =>
  import("../pages/vehiculos/VehiculosPage"),
);

const NuevoVehiculo = lazy(() =>
  import("../pages/vehiculos/NuevoVehiculo"),
);

const EditarVehiculo = lazy(() =>
  import("../pages/vehiculos/EditarVehiculo"),
);

const VehiculoDetalle = lazy(() =>
  import("../pages/vehiculos/VehiculoDetalle"),
);

const InventarioPage = lazy(() =>
  import("../pages/inventario/InventarioPage"),
);

const NuevoRepuesto = lazy(() =>
  import("../pages/inventario/NuevoRepuesto"),
);

const EditarRepuesto = lazy(() =>
  import("../pages/inventario/EditarRepuesto"),
);

const CotizacionesPage = lazy(() =>
  import("../pages/cotizaciones/CotizacionesPage"),
);

const CotizacionDetallePage = lazy(() =>
  import("../pages/cotizaciones/CotizacionDetallePage"),
);

const ImportacionDatosPage = lazy(() => import("../pages/importacion/ImportacionDatosPage"));

const ProveedoresPage = lazy(() =>
  import("../pages/compras/ProveedoresPage"),
);

const OrdenesCompraPage = lazy(() =>
  import("../pages/compras/OrdenesCompraPage"),
);

const OrdenCompraDetallePage = lazy(() =>
  import("../pages/compras/OrdenCompraDetallePage"),
);

const ComprasDashboardPage = lazy(() =>
  import("../pages/compras/ComprasDashboardPage"),
);

const SolicitudesCompraPage = lazy(() =>
  import("../pages/compras/SolicitudesCompraPage"),
);

const CuentasPorPagarPage = lazy(() =>
  import("../pages/compras/CuentasPorPagarPage"),
);

const ConciliacionComprasPage = lazy(() =>
  import("../pages/compras/ConciliacionComprasPage"),
);

const ProgramacionPagosPage = lazy(() =>
  import("../pages/compras/ProgramacionPagosPage"),
);

const TesoreriaPage = lazy(() =>
  import("../pages/compras/TesoreriaPage"),
);

const ConciliacionBancariaPage = lazy(() =>
  import("../pages/compras/ConciliacionBancariaPage"),
);

const ReportesComprasPage = lazy(() =>
  import("../pages/compras/ReportesComprasPage"),
);

const PresupuestoComprasPage = lazy(() =>
  import("../pages/compras/PresupuestoComprasPage"),
);

const FlujoCajaProyectadoPage = lazy(() =>
  import("../pages/compras/FlujoCajaProyectadoPage"),
);

const ContabilidadGeneralPage = lazy(() =>
  import("../pages/compras/ContabilidadGeneralPage"),
);


const OperacionIntegralPage = lazy(() =>
  import("../pages/operacion/OperacionIntegralPage"),
);

const ComercialExperienciaPage = lazy(() =>
  import("../pages/comercial/ComercialExperienciaPage"),
);
const RentabilidadPage = lazy(() => import("../pages/comercial/RentabilidadPage"));
const PortalClientesPage = lazy(() => import("../pages/comercial/PortalClientesPage"));
const PortalPublicoPage = lazy(() => import("../pages/comercial/PortalPublicoPage"));
const ReportesEjecutivosPage = lazy(() => import("../pages/reportes/ReportesEjecutivosPage"));
const MantenimientoPreventivoPage = lazy(() => import("../pages/mantenimiento/MantenimientoPreventivoPage"));
const PlanComercialPage = lazy(() => import("../pages/comercial/PlanComercialPage"));
const PreparacionProPage = lazy(() => import("../pages/sistema/PreparacionProPage"));

const EstadoSistemaPage = lazy(() =>
  import("../pages/sistema/EstadoSistemaPage"),
);

const SaludSistemaPage = lazy(() =>
  import("../pages/sistema/SaludSistemaPage"),
);

const NotFound = lazy(() =>
  import("../pages/NotFound"),
);

function Loader() {
  return <SGGLoadingScreen message="Cargando módulo..." />;
}

export default function AppRouter() {
  return (
    <BrowserRouter>
      <Suspense fallback={<Loader />}>
        <Routes>
          <Route
            path="/login"
            element={<Login />}
          />
          <Route path="/portal-cliente" element={<PortalPublicoPage />} />

          <Route element={<PrivateRoute />}>
            <Route element={<MainLayout />}>
              <Route element={<LeadershipRoute />}>
                <Route index element={<Dashboard />} />
              </Route>

              <Route
                path="mi-operacion"
                element={<OperationalHome />}
              />

              <Route
                element={<PermissionRoute permission="work_orders.view" />}
              >
                <Route path="mi-trabajo" element={<MiTrabajoPage />} />
                <Route path="mi-historial" element={<MiHistorialPage />} />
              </Route>

              <Route element={<PermissionRoute permission="receptions.create" />}>
                <Route path="mi-trabajo/nueva" element={<IntervencionTecnicaPage />} />
              </Route>

              <Route
                element={
                  <PermissionRoute permission="receptions.view" />
                }
              >
                <Route
                  path="agenda"
                  element={<AgendaPage />}
                />

                <Route
                  path="control-taller"
                  element={<Navigate to="/operacion-integral#taller" replace />}
                />

                <Route
                  path="taller-operativo"
                  element={<Navigate to="/operacion-integral" replace />}
                />

                <Route
                  path="recepcion"
                  element={<RecepcionPage />}
                />
              </Route>

              <Route element={<LeadershipRoute />}>
                <Route
                  path="ot"
                  element={<OrdenesPage />}
                />
              </Route>

              <Route
                element={<PermissionRoute permission="work_orders.view" />}
              >

                <Route
                  path="ot/:id"
                  element={<OrdenDetallePage />}
                />
              </Route>

              <Route
                element={
                  <PermissionRoute permission="quotes.manage" />
                }
              >
                <Route
                  path="cotizaciones"
                  element={<CotizacionesPage />}
                />
                <Route
                  path="cotizaciones/:id"
                  element={<CotizacionDetallePage />}
                />
              </Route>

              <Route
                element={
                  <PermissionRoute permission="work_orders.create" />
                }
              >
                <Route
                  path="ot/nueva"
                  element={<NuevaOT />}
                />
              </Route>

              <Route element={<PermissionRoute permission="clients.view" />}>
                <Route path="clientes" element={<ClientesPage />} />
              </Route>

              <Route element={<PermissionRoute permission="reports.view" />}>
                <Route path="reportes/ejecutivos" element={<ReportesEjecutivosPage />} />
              </Route>

              <Route element={<PermissionRoute permission="maintenance.view" />}>
                <Route path="mantenimiento/preventivo" element={<MantenimientoPreventivoPage />} />
              </Route>
              <Route element={<PermissionRoute permission="clients.create" />}>
                <Route path="clientes/nuevo" element={<NuevoCliente />} />
              </Route>

              <Route element={<PermissionRoute permission="vehicles.view" />}>
                <Route path="vehiculos" element={<VehiculosPage />} />
                <Route path="vehiculos/:id" element={<VehiculoDetalle />} />
              </Route>
              <Route element={<PermissionRoute permission="vehicles.create" />}>
                <Route path="vehiculos/nuevo" element={<NuevoVehiculo />} />
              </Route>
              <Route element={<PermissionRoute permission="vehicles.update" />}>
                <Route path="vehiculos/editar/:id" element={<EditarVehiculo />} />
              </Route>

              <Route
                path="inventario"
                element={<Navigate to="/compras/inventario" replace />}
              />

              <Route
                path="inventario/nuevo"
                element={<Navigate to="/compras/inventario/nuevo" replace />}
              />

              <Route
                path="inventario/editar/:id"
                element={<Navigate to="/compras/inventario" replace />}
              />

              <Route
                element={
                  <PermissionRoute permission="settings.manage" />
                }
              >
                <Route path="importacion" element={<ImportacionDatosPage />} />
              </Route>

              <Route
                element={
                  <PermissionRoute permission="purchasing.view" />
                }
              >
                <Route
                  path="compras"
                  element={<ComprasDashboardPage />}
                />
                <Route
                  path="compras/solicitudes"
                  element={<SolicitudesCompraPage />}
                />
                <Route
                  path="compras/conciliacion"
                  element={<ConciliacionComprasPage />}
                />
                <Route
                  path="compras/reportes"
                  element={<ReportesComprasPage />}
                />
                <Route
                  path="compras/proveedores"
                  element={<ProveedoresPage />}
                />
                <Route
                  path="compras/ordenes"
                  element={<OrdenesCompraPage />}
                />
                <Route
                  path="compras/ordenes/:id"
                  element={<OrdenCompraDetallePage />}
                />
              </Route>

              <Route element={<PermissionRoute permission="inventory.view" />}>
                <Route path="compras/inventario" element={<InventarioPage />} />
              </Route>
              <Route element={<PermissionRoute permission="inventory.manage" />}>
                <Route path="compras/inventario/nuevo" element={<NuevoRepuesto />} />
                <Route path="compras/inventario/editar/:id" element={<EditarRepuesto />} />
              </Route>

              <Route element={<PermissionRoute permission="finance.view" />}>
                <Route path="finanzas/rentabilidad" element={<RentabilidadPage />} />
                <Route path="compras/cuentas-por-pagar" element={<CuentasPorPagarPage />} />
                <Route path="compras/programacion-pagos" element={<ProgramacionPagosPage />} />
                <Route path="compras/tesoreria" element={<TesoreriaPage />} />
                <Route path="compras/conciliacion-bancaria" element={<ConciliacionBancariaPage />} />
                <Route path="compras/presupuesto" element={<PresupuestoComprasPage />} />
                <Route path="compras/flujo-caja-proyectado" element={<FlujoCajaProyectadoPage />} />
                <Route path="compras/contabilidad" element={<ContabilidadGeneralPage />} />
              </Route>

              <Route element={<PermissionRoute permission="clients.view" />}>
                <Route path="clientes/portal" element={<PortalClientesPage />} />
              </Route>


              <Route element={<LeadershipRoute />}>
                <Route
                  path="operacion-integral"
                  element={<OperacionIntegralPage />}
                />
              </Route>

              <Route
                element={
                  <PermissionRoute permission="users.view" />
                }
              >
                <Route
                  path="usuarios"
                  element={<Usuarios />}
                />
              </Route>

              <Route element={<PermissionRoute permission="settings.manage" />}>
                <Route path="comercial-experiencia" element={<ComercialExperienciaPage />} />
                <Route path="estado-sistema" element={<EstadoSistemaPage />} />
                <Route path="salud-sistema" element={<SaludSistemaPage />} />
                <Route path="configuracion/plan" element={<PlanComercialPage />} />
                <Route path="sistema/preparacion-pro" element={<PreparacionProPage />} />
              </Route>

              <Route
                path="*"
                element={<NotFound />}
              />
            </Route>
          </Route>
        </Routes>
      </Suspense>
    </BrowserRouter>
  );
}
