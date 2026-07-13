import {useEffect,useState} from "react";

import {obtenerDashboard} from "../services/dashboardApi";

export default function useDashboard(){

    const [loading,setLoading]=useState(true);

    const [dashboard,setDashboard]=useState(null);

    useEffect(()=>{

        cargar();

    },[]);

    async function cargar(){

        try{

            const data=await obtenerDashboard();

            setDashboard(data);

        }

        finally{

            setLoading(false);

        }

    }

    return{

        loading,

        dashboard,

        recargar:cargar

    };

}