import {

Dialog,
DialogTitle,
DialogContent

} from "@mui/material";

import ClienteForm from "./ClienteForm";

export default function ClienteDialog({

open,

onClose,

cliente,

guardar

}){

return(

<Dialog

open={open}

onClose={onClose}

maxWidth="md"

fullWidth

>

<DialogTitle>

{cliente ? "Editar Cliente" : "Nuevo Cliente"}

</DialogTitle>

<DialogContent>

<ClienteForm

cliente={cliente}

guardar={guardar}

/>

</DialogContent>

</Dialog>

);

}