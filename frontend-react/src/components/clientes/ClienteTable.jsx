import { DataGrid } from "@mui/x-data-grid";
import { IconButton } from "@mui/material";
import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";

export default function ClienteTable({
    clientes,
    onEditar,
    onEliminar
}) {

    const columns = [

        {
            field: "id",
            headerName: "ID",
            width: 80
        },

        {
            field: "nombre",
            headerName: "Nombre",
            flex: 1
        },

        {
            field: "telefono",
            headerName: "Teléfono",
            flex: 1
        },

        {
            field: "email",
            headerName: "Correo",
            flex: 1
        },

        {
            field: "direccion",
            headerName: "Dirección",
            flex: 1
        },

        {
            field: "acciones",
            headerName: "Acciones",
            width: 120,

            renderCell: (params) => (

                <>

                    <IconButton
                        color="primary"
                        onClick={() => onEditar(params.row)}
                    >

                        <EditIcon/>

                    </IconButton>

                    <IconButton
                        color="error"
                        onClick={() => onEliminar(params.row.id)}
                    >

                        <DeleteIcon/>

                    </IconButton>

                </>

            )

        }

    ];

    return (

        <DataGrid

            rows={clientes}

            columns={columns}

            pageSizeOptions={[10,20,50]}

            initialState={{
                pagination:{
                    paginationModel:{
                        pageSize:10
                    }
                }
            }}

        />

    );

}