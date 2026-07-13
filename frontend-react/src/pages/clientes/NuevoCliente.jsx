import {

Box,
Typography,
Paper

} from "@mui/material";

import ClienteForm from "./ClienteForm";

export default function NuevoCliente(){

return(

<Box>

<Typography

variant="h4"

fontWeight="bold"

mb={3}

>

Nuevo Cliente

</Typography>

<Paper sx={{p:4}}>

<ClienteForm/>

</Paper>

</Box>

);

}