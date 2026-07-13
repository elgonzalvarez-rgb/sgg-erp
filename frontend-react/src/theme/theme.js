import { createTheme } from "@mui/material/styles";

const theme = createTheme({

    palette: {

        mode: "dark",

        primary: {

            main: "#1565c0",

        },

        secondary: {

            main: "#00bcd4",

        },

        background: {

            default: "#111827",

            paper: "#1f2937",

        },

    },

    shape: {

        borderRadius: 10,

    },

});

export default theme;