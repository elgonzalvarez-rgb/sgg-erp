const VERSION = 1;

function key(identity) {
  const safe = String(identity || "anonymous")
    .trim().toLowerCase().replace(/[^a-z0-9_-]+/g, "_");
  return `sgg_agenda_v${VERSION}_${safe}`;
}

export function loadAgenda(identity) {
  try {
    const value = JSON.parse(localStorage.getItem(key(identity)) || "[]");
    return Array.isArray(value) ? value : [];
  } catch {
    return [];
  }
}

export function saveAgenda(identity, events) {
  localStorage.setItem(key(identity), JSON.stringify(Array.isArray(events) ? events.slice(0, 1000) : []));
}

export function newAgendaId() {
  return crypto?.randomUUID?.() || `agenda-${Date.now()}-${Math.random().toString(16).slice(2)}`;
}
