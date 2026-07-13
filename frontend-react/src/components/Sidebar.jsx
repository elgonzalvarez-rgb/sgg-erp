import {
    Drawer,
    Toolbar,
    Typography,
    List,
    ListItemButton,
    ListItemText
} from "@mui/material";

import { Link, useLocation } from "react-router-dom";

const drawerWidth = 260;

const menu = [
    { text: "Dashboard", path: "/" },
    { text: "Clientes", path: "/clientes" },
    { text: "Vehículos", path: "/vehiculos" },
    { text: "Órdenes", path: "/ordenes" },
    { text: "Agenda", path: "/agenda" },
    { text: "Inventario", path: "/inventario" },
    { text: "Reportes", path: "/reportes" },
    { text: "Configuración", path: "/configuracion" }
];

export default function Sidebar() {

    const location = useLocation();

    return (

        <Drawer
            variant="permanent"
            sx={{
                width: drawerWidth,
                flexShrink: 0,

                "& .MuiDrawer-paper": {
                    width: drawerWidth,
                    boxSizing: "border-box",
                    backgroundColor: "#0D47A1",
                    color: "#FFFFFF"
                }
            }}
        >

            <Toolbar>

                <Typography
                    variant="h6"
                    fontWeight="bold"
                >
                    SGG ERP
                </Typography>

            </Toolbar>

            <List>

                {menu.map((item) => (

                    <ListItemButton
                        key={item.path}
                        component={Link}
                        to={item.path}
                        selected={location.pathname === item.path}
                        sx={{
                            color: "#FFFFFF",

                            "&.Mui-selected": {
                                backgroundColor: "#1565C0"
                            },

                            "&.Mui-selected:hover": {
                                backgroundColor: "#1976D2"
                            },

                            "&:hover": {
                                backgroundColor: "#1565C0"
                            }
                        }}
                    >

                        <ListItemText primary={item.text} />

                    </ListItemButton>

                ))}

            </List>

        </Drawer>

    );

}