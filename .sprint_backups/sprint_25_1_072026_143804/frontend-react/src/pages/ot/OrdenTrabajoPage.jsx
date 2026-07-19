import {

useEffect,
useState

} from "react";

import {

useNavigate

} from "react-router-dom";

import {

obtenerOT

} from "../../services/ordenTrabajoApi";

import OTTable from "./OTTable";

export default function OrdenTrabajoPage(){

const navigate=useNavigate();

const [

rows,

setRows

]=useState([]);

useEffect(()=>{

async function cargar(){

const datos=await obtenerOT();

setRows(datos);

}

cargar();

},[]);

return(

<OTTable

rows={rows}

onNueva={()=>navigate("/ot/nueva")}

/>

);

}