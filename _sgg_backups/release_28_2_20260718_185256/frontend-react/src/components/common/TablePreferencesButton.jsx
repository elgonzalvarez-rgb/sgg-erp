import { useEffect, useState } from "react";
import { Button, Checkbox, Dialog, DialogActions, DialogContent, DialogTitle, List, ListItem, ListItemText, Typography } from "@mui/material";
import TuneIcon from "@mui/icons-material/Tune";
import { useAuth } from "../../context/AuthContext";

export default function TablePreferencesButton({ storageKey, columns, onChange }) {
  const { usuario } = useAuth();
  const personalKey = `${storageKey}_${usuario?.id || usuario?.correo || "local"}`;
  const defaults = columns.map((column) => ({ ...column, visible: column.visible !== false }));
  const read = () => { try { const saved = JSON.parse(localStorage.getItem(personalKey)); return Array.isArray(saved) ? saved : defaults; } catch { return defaults; } };
  const [open, setOpen] = useState(false); const [items, setItems] = useState(read); const [dragged, setDragged] = useState(null);
  useEffect(() => { onChange?.(items); }, []);
  function save() { localStorage.setItem(personalKey, JSON.stringify(items)); onChange?.(items); setOpen(false); }
  function reset() { setItems(defaults); localStorage.removeItem(personalKey); onChange?.(defaults); }
  return <><Button variant="outlined" startIcon={<TuneIcon />} onClick={() => setOpen(true)}>Personalizar tabla</Button>
    <Dialog open={open} onClose={() => setOpen(false)} fullWidth maxWidth="xs"><DialogTitle>Personalizar tabla</DialogTitle><DialogContent>
      <Typography variant="body2" color="text.secondary">Muestra, oculta y ordena columnas arrastrándolas.</Typography>
      <List>{items.map((item, index) => <ListItem key={item.id} draggable onDragStart={() => setDragged(index)} onDragOver={e => e.preventDefault()} onDrop={() => { if (dragged === null || dragged === index) return; const next=[...items]; const [moved]=next.splice(dragged,1); next.splice(index,0,moved); setItems(next); setDragged(null); }} sx={{ cursor:"grab", border:1, borderColor:"divider", borderRadius:1, my:.75 }}>
        <Checkbox checked={item.visible !== false} disabled={item.required} onChange={e => setItems(current => current.map(c => c.id === item.id ? {...c,visible:e.target.checked}:c))}/><ListItemText primary={item.label} secondary="Arrastra para cambiar el orden"/>
      </ListItem>)}</List>
    </DialogContent><DialogActions><Button onClick={reset}>Restablecer</Button><Button onClick={() => setOpen(false)}>Cancelar</Button><Button variant="contained" onClick={save}>Guardar</Button></DialogActions></Dialog></>;
}
