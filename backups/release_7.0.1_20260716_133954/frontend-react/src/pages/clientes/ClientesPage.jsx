import {

Box,
Typography,
Button

} from "@mui/material";

import {Link} from "react-router-dom";

import ClientesTable from "./ClientesTable";

export default function ClientesPage(){

return(

<Box>

<Box

display="flex"

justifyContent="space-between"

mb={4}

>

<Typography

variant="h4"

fontWeight="bold"

>

Clientes

</Typography>

<Button

component={Link}

to="/clientes/nuevo"

variant="contained"

>

Nuevo Cliente

</Button>

</Box>

<ClientesTable/>

</Box>

);

}