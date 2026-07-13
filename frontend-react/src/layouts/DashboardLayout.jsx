import { Box } from "@mui/material";
import { Outlet } from "react-router-dom";

import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

export default function DashboardLayout() {

    return (

        <Box sx={{ display: "flex" }}>

            <Sidebar />

            <Box
                component="main"
                sx={{
                    flexGrow: 1,
                    bgcolor: "#f5f6fa",
                    minHeight: "100vh",
                    ml: "260px"
                }}
            >

                <Navbar />

                <Box sx={{ mt: 8, p: 4 }}>
                    <Outlet />
                </Box>

            </Box>

        </Box>

    );

}