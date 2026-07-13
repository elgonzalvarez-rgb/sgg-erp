import { AppBar, Toolbar, Typography } from "@mui/material";

export default function Navbar() {

    return (

        <AppBar
            position="fixed"
            sx={{
                width: "calc(100% - 260px)",
                ml: "260px",
                bgcolor: "#0D47A1"
            }}
        >

            <Toolbar>

                <Typography
                    variant="h6"
                    sx={{ fontWeight: "bold" }}
                >

                    Sistema de Gestión SGG

                </Typography>

            </Toolbar>

        </AppBar>

    );

}