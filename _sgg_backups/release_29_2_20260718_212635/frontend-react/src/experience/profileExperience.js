const normalize = (value) => String(value || "").trim().toUpperCase();

export function getRoleCode(usuario) {
  return normalize(
    usuario?.role?.code
      || usuario?.rol?.codigo
      || usuario?.role_code
      || usuario?.rol
      || usuario?.role?.name,
  );
}

export function getProfileExperience(usuario) {
  const role = getRoleCode(usuario);

  if (role.includes("TECNICO") || role.includes("TÉCNICO") || role.includes("MECHANIC") || role.includes("MECAN")) {
    return {
      key: "mechanic",
      title: "Mi jornada de taller",
      subtitle: "Trabajos, tiempos y solicitudes en un solo lugar.",
      accent: "primary",
      highlights: ["Trabajo actual", "Próxima OT", "Trabajos pausados", "Solicitudes"],
    };
  }

  if (role.includes("RECEPTION") || role.includes("RECEPC")) {
    return {
      key: "reception",
      title: "Recepción del taller",
      subtitle: "Ingresa vehículos y acompaña al cliente hasta la entrega.",
      accent: "info",
      highlights: ["Nueva recepción", "Ingresos de hoy", "Entregas pendientes", "Clientes esperando"],
    };
  }

  if (role.includes("WAREHOUSE") || role.includes("BODEG") || role.includes("INVENT")) {
    return {
      key: "warehouse",
      title: "Bodega e inventario",
      subtitle: "Solicitudes, entregas y stock crítico desde cualquier dispositivo.",
      accent: "warning",
      highlights: ["Solicitudes nuevas", "Entregas pendientes", "Stock crítico", "Recepciones de compra"],
    };
  }

  if (role.includes("PURCHAS") || role.includes("COMPRA")) {
    return {
      key: "purchasing",
      title: "Compras y abastecimiento",
      subtitle: "Prioriza solicitudes y evita que una OT se detenga por repuestos.",
      accent: "warning",
      highlights: ["Solicitudes críticas", "Órdenes abiertas", "Compras atrasadas", "Recepciones pendientes"],
    };
  }

  if (role.includes("FINANC") || role.includes("ACCOUNT") || role.includes("CONTAB")) {
    return {
      key: "finance",
      title: "Finanzas y contabilidad",
      subtitle: "Control de compromisos, pagos y rentabilidad operacional.",
      accent: "success",
      highlights: ["Cuentas por pagar", "Flujo de caja", "Conciliaciones", "Alertas financieras"],
    };
  }

  if (role.includes("WORKSHOP") || role.includes("JEFE") || role.includes("SUPERV")) {
    return {
      key: "workshop_lead",
      title: "Centro de mando del taller",
      subtitle: "Prioridades, mecánicos y aprobaciones en tiempo real.",
      accent: "secondary",
      highlights: ["OT en ejecución", "Aprobaciones", "Mecánicos disponibles", "Trabajos pausados"],
    };
  }

  if (role.includes("ADMIN")) {
    return {
      key: "admin",
      title: "Administración SGG",
      subtitle: "Usuarios, permisos, configuración y salud del sistema.",
      accent: "secondary",
      highlights: ["Usuarios", "Roles y permisos", "Configuración", "Auditoría"],
    };
  }

  return {
    key: "management",
    title: "Gestión ejecutiva",
    subtitle: "Resumen del taller, alertas y decisiones prioritarias.",
    accent: "primary",
    highlights: ["Operación del día", "OT atrasadas", "Rentabilidad", "Alertas críticas"],
  };
}
