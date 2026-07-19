import {
    Paper,
    Grid,
    TextField
} from "@mui/material";

export default function FiltroStock({

    filtro,
    setFiltro

}){

    return(

        <Paper sx={{p:2,mb:3}}>

            <Grid container spacing={2}>

                <Grid size={{ xs: 12, md: 6, }}>

                    <TextField

                        fullWidth

                        label="Buscar repuesto"

                        value={filtro}

                        onChange={(e)=>setFiltro(e.target.value)}

                    />

                </Grid>

            </Grid>

        </Paper>

    );

}