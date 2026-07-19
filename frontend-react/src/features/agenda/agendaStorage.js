const VERSION = 2;
const MAX_EVENTS = 2000;

export const DEFAULT_RESOURCES = {
  mechanics: [
    {
      id: "mec-1",
      name: "Mecánico 1",
      active: true,
    },
    {
      id: "mec-2",
      name: "Mecánico 2",
      active: true,
    },
  ],
  bays: [
    {
      id: "bahia-1",
      name: "Bahía 1",
      active: true,
    },
    {
      id: "bahia-2",
      name: "Bahía 2",
      active: true,
    },
  ],
  lifts: [
    {
      id: "elevador-1",
      name: "Elevador 1",
      active: true,
    },
  ],
};

export const DEFAULT_SETTINGS = {
  workdayStart: 8,
  workdayEnd: 18,
  slotMinutes: 60,
  capacityHoursPerMechanic: 8,
};


function identityKey(identity) {
  return String(identity || "anonymous")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_-]+/g, "_");
}


function storageKey(identity) {
  return `sgg_agenda_v${VERSION}_${identityKey(identity)}`;
}


function legacyKey(identity) {
  return `sgg_agenda_v1_${identityKey(identity)}`;
}


function safeParse(raw, fallback) {
  if (!raw) {
    return fallback;
  }

  try {
    return JSON.parse(raw);
  } catch {
    return fallback;
  }
}


function defaultState() {
  return {
    events: [],
    resources: DEFAULT_RESOURCES,
    settings: DEFAULT_SETTINGS,
  };
}


export function loadAgendaState(identity) {
  const current = safeParse(
    localStorage.getItem(storageKey(identity)),
    null,
  );

  if (current && typeof current === "object") {
    return {
      ...defaultState(),
      ...current,
      events: Array.isArray(current.events)
        ? current.events
        : [],
      resources: {
        ...DEFAULT_RESOURCES,
        ...(current.resources || {}),
      },
      settings: {
        ...DEFAULT_SETTINGS,
        ...(current.settings || {}),
      },
    };
  }

  const legacy = safeParse(
    localStorage.getItem(legacyKey(identity)),
    [],
  );

  if (Array.isArray(legacy) && legacy.length > 0) {
    return {
      ...defaultState(),
      events: legacy.map((event) => ({
        ...event,
        status: event.status || "PROGRAMADA",
        mechanicId: event.mechanicId || "",
        bayId: event.bayId || "",
        liftId: event.liftId || "",
        estimatedHours:
          Number(event.estimatedHours) || 1,
      })),
    };
  }

  return defaultState();
}


export function saveAgendaState(identity, state) {
  const safeState = {
    events: Array.isArray(state?.events)
      ? state.events.slice(0, MAX_EVENTS)
      : [],
    resources: {
      ...DEFAULT_RESOURCES,
      ...(state?.resources || {}),
    },
    settings: {
      ...DEFAULT_SETTINGS,
      ...(state?.settings || {}),
    },
  };

  localStorage.setItem(
    storageKey(identity),
    JSON.stringify(safeState),
  );
}


export function newAgendaId(prefix = "agenda") {
  if (
    typeof crypto !== "undefined" &&
    typeof crypto.randomUUID === "function"
  ) {
    return `${prefix}-${crypto.randomUUID()}`;
  }

  return (
    `${prefix}-${Date.now()}-` +
    Math.random().toString(16).slice(2)
  );
}
