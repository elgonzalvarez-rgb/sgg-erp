import {

    ResponsiveContainer,

    LineChart,

    Line,

    CartesianGrid,

    XAxis,

    YAxis,

    Tooltip,

} from "recharts";

const data = [

    { mes:"Ene", ot:8 },

    { mes:"Feb", ot:12 },

    { mes:"Mar", ot:15 },

    { mes:"Abr", ot:9 },

    { mes:"May", ot:18 },

    { mes:"Jun", ot:22 },

];

export default function OrdersChart(){

    return(

        <ResponsiveContainer
            width="100%"
            height={300}
        >

            <LineChart data={data}>

                <CartesianGrid strokeDasharray="4 4"/>

                <XAxis dataKey="mes"/>

                <YAxis/>

                <Tooltip/>

                <Line
                    type="monotone"
                    dataKey="ot"
                />

            </LineChart>

        </ResponsiveContainer>

    )

}