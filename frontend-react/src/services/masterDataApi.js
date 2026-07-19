import api from '../api/api';
export function templateUrl(){return `${api.defaults.baseURL}/master-data/template`;}
export async function importarDatos(file,mode='OMITIR',dryRun=true){const form=new FormData();form.append('file',file);form.append('mode',mode);form.append('dry_run',String(dryRun));const r=await api.post('/master-data/import',form,{headers:{'Content-Type':'multipart/form-data'}});return r.data?.data??r.data;}
export async function descargarPlantilla(){const r=await api.get('/master-data/template',{responseType:'blob'});const u=URL.createObjectURL(r.data);const a=document.createElement('a');a.href=u;a.download='PLANTILLA_IMPORTACION_SGG.xlsx';a.click();URL.revokeObjectURL(u);}
