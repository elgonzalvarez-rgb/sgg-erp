import { useEffect, useState } from "react";

import {
    Grid,
    Typography,
    CircularProgress,
} from "@mui/material";

import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import PeopleIcon from "@mui/icons-material/People";
import BuildIcon from "@mui/icons-material/Build";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";

import KPICard from "../../components/dashboard/KPICard";
import OrdersChart from "../../components/dashboard/OrdersChart";
import RecentOrders from "../../components/dashboard/RecentOrders";
import UpcomingMaintenance from "../../components/dashboard/UpcomingMaintenance";

import { getDashboard } from "../../services/dashboardApi";

export default function Dashboard() {

    const [dashboard, setDashboard] = useState(null);

    useEffect(() => {

        async function cargarDashboard() {

            try {

                const datos = await getDashboard();

                console.log(datos);

                setDashboard(datos);

            } catch (error) {

                console.error(error);

                // Datos de respaldo mientras el backend no esté listo
                setDashboard({
                    vehiculos: 0,
                    clientes: 0,
                    ordenes_abiertas: 0,
                    facturacion_mes: 0,
                });

            }

        }

        cargarDashboard();

    }, []);

    if (!dashboard) {

        return (
            <CircularProgress />
        );

    }

    return (

        <>

            <Typography
                variant="h4"
                fontWeight="bold"
                mb={4}
            >
                Bienvenido Gonzalo
            </Typography>

            <Grid container spacing={3}>

                <Grid item xs={12} md={3}>
                    <KPICard
                        title="Vehículos"
                        value={dashboard.vehiculos}
                        icon={<DirectionsCarIcon fontSize="large" />}
                        color="#1976d2"
                    />
                </Grid>

                <Grid item xs={12} md={3}>
                    <KPICard
                        title="Clientes"
                        value={dashboard.clientes}
                        icon={<PeopleIcon fontSize="large" />}
                        color="#2e7d32"
                    />
                </Grid>

                <Grid item xs={12} md={3}>
                    <KPICard
                        title="OT Abiertas"
                        value={dashboard.ordenes_abiertas}
                        icon={<BuildIcon fontSize="large" />}
                        color="#ed6c02"
                    />
                </Grid>

                <Grid item xs={12} md={3}>
                    <KPICard
                        title="Facturación Mes"
                        value={`$ ${dashboard.facturacion_mes}`}
                        icon={<ReceiptLongIcon fontSize="large" />}
                        color="#9c27b0"
                    />
                </Grid>

                <Grid item xs={12}>
                    <OrdersChart />
                </Grid>

                <Grid item xs={12} md={6}>
                    <RecentOrders />
                </Grid>

                <Grid item xs={12} md={6}>
                    <UpcomingMaintenance />
                </Grid>

            </Grid>

        </>

    );

}