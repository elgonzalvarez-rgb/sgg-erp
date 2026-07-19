import { useEffect, useRef, useState } from "react";
import { Alert, Box, Button, Card, CardContent, CircularProgress, ImageList, ImageListItem, Stack, TextField, Typography } from "@mui/material";
import CameraAltIcon from "@mui/icons-material/CameraAlt";
import AddPhotoAlternateIcon from "@mui/icons-material/AddPhotoAlternate";
import { descargarFotoRecepcion, listarFotosRecepcion, subirFotoRecepcion } from "../../api/receptionPhotosApi";

export default function ReceptionPhotosPanel({ receptionId, editable }) {
  const inputRef = useRef(null);
  const [photos, setPhotos] = useState([]);
  const [caption, setCaption] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState(null);

  async function load() {
    if (!receptionId) return;
    try {
      const data = await listarFotosRecepcion(receptionId);
      const items = Array.isArray(data) ? data : [];
      const hydrated = await Promise.all(items.map(async (item) => ({
        ...item,
        objectUrl: URL.createObjectURL(await descargarFotoRecepcion(receptionId, item.id)),
      })));
      setPhotos((previous) => {
        previous.forEach((item) => item.objectUrl && URL.revokeObjectURL(item.objectUrl));
        return hydrated;
      });
    } catch (error) {
      setNotice({ severity: "error", message: error?.response?.data?.error?.message || "No fue posible cargar las fotografías." });
    }
  }

  useEffect(() => { load(); }, [receptionId]);

  async function upload(event) {
    const file = event.target.files?.[0];
    event.target.value = "";
    if (!file) return;
    setBusy(true);
    try {
      await subirFotoRecepcion(receptionId, file, caption.trim());
      setCaption("");
      setNotice({ severity: "success", message: "Fotografía incorporada a la recepción." });
      await load();
    } catch (error) {
      setNotice({ severity: "error", message: error?.response?.data?.error?.message || "No fue posible subir la fotografía." });
    } finally {
      setBusy(false);
    }
  }

  if (!receptionId) return null;

  return (
    <Card sx={{ mb: 2 }}>
      <CardContent>
        <Stack direction={{ xs: "column", sm: "row" }} gap={2} sx={{ justifyContent: "space-between", alignItems: { sm: "center" } }}>
          <Box>
            <Typography variant="h6" fontWeight={800}>Evidencia fotográfica</Typography>
            <Typography variant="body2" color="text.secondary">Fotografía el estado inicial, hallazgos y trabajo terminado.</Typography>
          </Box>
          <Button variant="contained" startIcon={busy ? <CircularProgress size={18} color="inherit" /> : <CameraAltIcon />} disabled={!editable || busy} onClick={() => inputRef.current?.click()}>
            Tomar fotografía
          </Button>
          <input ref={inputRef} hidden type="file" accept="image/jpeg,image/png,image/webp" capture="environment" onChange={upload} />
        </Stack>
        <TextField fullWidth label="Descripción de la fotografía" placeholder="Ej.: Fuga detectada antes de intervenir" value={caption} onChange={(event) => setCaption(event.target.value)} disabled={!editable || busy} sx={{ mt: 2 }} />
        {notice && <Alert severity={notice.severity} onClose={() => setNotice(null)} sx={{ mt: 2 }}>{notice.message}</Alert>}
        {photos.length ? (
          <ImageList cols={2} gap={8} sx={{ mt: 2 }}>
            {photos.map((photo) => (
              <ImageListItem key={photo.id}>
                <img src={photo.objectUrl} alt={photo.caption || "Evidencia de recepción"} loading="lazy" style={{ borderRadius: 8, minHeight: 140, objectFit: "cover" }} />
                <Typography variant="caption" sx={{ mt: 0.5 }}>{photo.caption || "Sin descripción"}</Typography>
              </ImageListItem>
            ))}
          </ImageList>
        ) : <Alert icon={<AddPhotoAlternateIcon />} severity="info" sx={{ mt: 2 }}>Todavía no hay fotografías en esta recepción.</Alert>}
      </CardContent>
    </Card>
  );
}
