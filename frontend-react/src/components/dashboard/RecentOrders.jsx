import {

Paper,

Typography,

List,

ListItem,

ListItemText,

} from "@mui/material";

export default function RecentOrders(){

const data=[

"OT-001 Volvo FH",

"OT-002 Mercedes Actros",

"OT-003 Scania R450",

"OT-004 Iveco",

];

return(

<Paper sx={{p:3}}>

<Typography
variant="h6"
mb={2}
>

Últimas OT

</Typography>

<List>

{

data.map((x)=>(

<ListItem key={x}>

<ListItemText primary={x}/>

</ListItem>

))

}

</List>

</Paper>

)

}