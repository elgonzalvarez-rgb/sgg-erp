import {

Drawer,
Toolbar,
List,
ListItemButton,
ListItemIcon,
ListItemText

} from "@mui/material";

import DashboardIcon from "@mui/icons-material/Dashboard";
import AssignmentIcon from "@mui/icons-material/Assignment";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import PeopleIcon from "@mui/icons-material/People";
import InventoryIcon from "@mui/icons-material/Inventory";
import FactCheckIcon from "@mui/icons-material/FactCheck";

import { Link, useLocation } from "react-router-dom";

const drawerWidth = 260;

export default function Sidebar(){

const location = useLocation();

const menu=[

{

texto:"Dashboard",

icon:<DashboardIcon/>,

ruta:"/"

},

{

texto:"Recepción",

icon:<FactCheckIcon/>,

ruta:"/recepcion"

},

{

texto:"Órdenes",

icon:<AssignmentIcon/>,

ruta:"/ot"

},

{

texto:"Clientes",

icon:<PeopleIcon/>,

ruta:"/clientes"

},

{

texto:"Vehículos",

icon:<DirectionsCarIcon/>,

ruta:"/vehiculos"

},

{

texto:"Inventario",

icon:<InventoryIcon/>,

ruta:"/inventario"

}

];

return(

<Drawer

variant="permanent"

sx={{

width:drawerWidth,

flexShrink:0,

"& .MuiDrawer-paper":{

width:drawerWidth,

boxSizing:"border-box"

}

}}

>

<Toolbar/>

<List>

{

menu.map((item)=>(

<ListItemButton

key={item.texto}

component={Link}

to={item.ruta}

selected={location.pathname===item.ruta}

>

<ListItemIcon>

{item.icon}

</ListItemIcon>

<ListItemText

primary={item.texto}

/>

</ListItemButton>

))

}

</List>

</Drawer>

);

}