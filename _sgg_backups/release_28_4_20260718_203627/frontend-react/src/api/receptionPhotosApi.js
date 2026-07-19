import api from "./api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarFotosRecepcion(receptionId) {
  return unwrap(await api.get(`/receptions/${receptionId}/photos`));
}

export async function subirFotoRecepcion(receptionId, file, caption = "", stage = "INICIAL") {
  const dataUrl = await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(reader.error || new Error("No fue posible leer la fotografía."));
    reader.readAsDataURL(file);
  });
  const dataBase64 = dataUrl.includes(",") ? dataUrl.split(",", 2)[1] : dataUrl;
  return unwrap(await api.post(`/receptions/${receptionId}/photos`, {
    filename: file.name || "foto.jpg",
    content_type: file.type,
    data_base64: dataBase64,
    caption,
    stage,
  }));
}

export async function descargarFotoRecepcion(receptionId, photoId) {
  const response = await api.get(`/receptions/${receptionId}/photos/${photoId}/file`, { responseType: "blob" });
  return response.data;
}
