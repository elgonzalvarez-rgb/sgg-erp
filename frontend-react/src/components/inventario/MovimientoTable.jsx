import {

    Paper,
    Table,
    TableHead,
    TableBody,
    TableRow,
    TableCell

} from "@mui/material";

export default function MovimientoTable({

    datos=[]

}){

    return(

        <Paper>

            <Table>

                <TableHead>

                    <TableRow>

                        <TableCell>ID</TableCell>

                        <TableCell>Nombre</TableCell>

                        <TableCell>Código</TableCell>

                        <TableCell>Stock</TableCell>

                        <TableCell>Mínimo</TableCell>

                    </TableRow>

                </TableHead>

                <TableBody>

                    {

                        datos.map((item)=>(

                            <TableRow key={item.id}>

                                <TableCell>{item.id}</TableCell>

                                <TableCell>{item.nombre}</TableCell>

                                <TableCell>{item.codigo}</TableCell>

                                <TableCell>{item.stock}</TableCell>

                                <TableCell>{item.stock_minimo}</TableCell>

                            </TableRow>

                        ))

                    }

                </TableBody>

            </Table>

        </Paper>

    );

}