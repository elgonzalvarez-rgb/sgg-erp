import {
  alpha,
  createTheme,
} from "@mui/material/styles";


const primary = "#39cf6b";
const secondary = "#25b36a";
const background = "#0f1726";
const paper = "#1c2737";
const panel = "#243244";
const border = "#3a4a5f";
const textPrimary = "#f7f9fc";
const textSecondary = "#b9c4d3";


const theme = createTheme({
  palette: {
    mode: "dark",
    primary: {
      main: primary,
      light: "#63a4ff",
      dark: "#0d4f9e",
      contrastText: "#ffffff",
    },
    secondary: {
      main: secondary,
      light: "#65e19c",
      dark: "#087c3e",
      contrastText: "#06150d",
    },
    success: {
      main: "#2fbf71",
    },
    warning: {
      main: "#f4b740",
    },
    error: {
      main: "#ef5350",
    },
    info: {
      main: "#42a5f5",
    },
    background: {
      default: background,
      paper,
    },
    text: {
      primary: textPrimary,
      secondary: textSecondary,
    },
    divider: border,
  },

  shape: {
    borderRadius: 12,
  },

  typography: {
    fontFamily: [
      "Inter",
      "Segoe UI",
      "Roboto",
      "Arial",
      "sans-serif",
    ].join(","),
    h4: {
      fontWeight: 750,
      letterSpacing: "-0.025em",
    },
    h5: {
      fontWeight: 700,
      letterSpacing: "-0.015em",
    },
    h6: {
      fontWeight: 700,
    },
    button: {
      fontWeight: 700,
      textTransform: "none",
      letterSpacing: "0.01em",
    },
  },

  components: {
    MuiCssBaseline: {
      styleOverrides: {
        body: {
          backgroundImage:
            "linear-gradient(145deg, #0f1726 0%, #111d2e 55%, #0c1420 100%)",
          minHeight: "100vh",
        },
      },
    },

    MuiCard: {
      styleOverrides: {
        root: {
          border: `1px solid ${border}`,
          backgroundImage:
            `linear-gradient(160deg, ${paper} 0%, ${alpha(panel, 0.72)} 100%)`,
          boxShadow:
            "0 12px 30px rgba(0, 0, 0, 0.18)",
          overflow: "visible",
        },
      },
    },

    MuiCardContent: {
      styleOverrides: {
        root: {
          padding: 24,
          "&:last-child": {
            paddingBottom: 24,
          },
        },
      },
    },

    MuiPaper: {
      styleOverrides: {
        outlined: {
          borderColor: border,
          backgroundColor: alpha(
            panel,
            0.64,
          ),
        },
      },
    },

    MuiInputLabel: {
      styleOverrides: {
        root: {
          color: "#c7d2e1",
          fontWeight: 600,
          maxWidth: "calc(100% - 26px)",
          overflow: "visible",
          whiteSpace: "nowrap",
          textOverflow: "clip",
          "&.Mui-focused": {
            color: "#8ec5ff",
          },
          "&.MuiInputLabel-shrink": {
            backgroundColor: paper,
            paddingInline: 5,
            borderRadius: 4,
          },
        },
      },
    },

    MuiOutlinedInput: {
      styleOverrides: {
        root: {
          minHeight: 48,
          backgroundColor:
            alpha("#0d1522", 0.42),
          transition:
            "border-color 160ms ease, box-shadow 160ms ease, background-color 160ms ease",
          "& .MuiOutlinedInput-notchedOutline": {
            borderColor: "#53647a",
          },
          "&:hover .MuiOutlinedInput-notchedOutline": {
            borderColor: "#7d91aa",
          },
          "&.Mui-focused": {
            backgroundColor:
              alpha("#14243a", 0.8),
            boxShadow:
              `0 0 0 3px ${alpha(primary, 0.2)}`,
          },
          "&.Mui-focused .MuiOutlinedInput-notchedOutline": {
            borderWidth: 1.5,
          },
        },
        input: {
          paddingTop: 13,
          paddingBottom: 13,
        },
      },
    },

    MuiFormControl: {
      styleOverrides: {
        root: {
          minWidth: 0,
        },
      },
    },

    MuiAutocomplete: {
      styleOverrides: {
        root: {
          minWidth: 0,
        },
        inputRoot: {
          paddingTop: "3px !important",
          paddingBottom: "3px !important",
        },
        paper: {
          border: `1px solid ${border}`,
          backgroundColor: "#192536",
        },
        option: {
          minHeight: 44,
          alignItems: "center",
        },
      },
    },

    MuiSelect: {
      styleOverrides: {
        select: {
          minHeight: "auto",
          display: "flex",
          alignItems: "center",
        },
      },
    },

    MuiButton: {
      defaultProps: {
        disableElevation: true,
      },
      styleOverrides: {
        root: {
          minHeight: 44,
          borderRadius: 10,
          paddingInline: 18,
          "@media (max-width:600px)": {
            minHeight: 48,
            width: "100%",
            borderRadius: 12,
            paddingInline: 16,
            fontSize: "0.95rem",
          },
        },
        containedPrimary: {
          boxShadow:
            `0 8px 18px ${alpha(primary, 0.25)}`,
        },
      },
    },

    MuiDialogActions: {
      styleOverrides: {
        root: {
          gap: 10,
          "@media (max-width:600px)": {
            padding: 16,
            flexDirection: "column-reverse",
            alignItems: "stretch",
            "& > :not(style) ~ :not(style)": { marginLeft: 0 },
          },
        },
      },
    },

    MuiDivider: {
      styleOverrides: {
        root: {
          borderColor: alpha(
            "#9fb0c5",
            0.24,
          ),
        },
      },
    },

    MuiStepLabel: {
      styleOverrides: {
        label: {
          marginTop: 8,
          color: textSecondary,
          fontWeight: 600,
          "&.Mui-active, &.Mui-completed": {
            color: textPrimary,
            fontWeight: 700,
          },
        },
      },
    },

    MuiRadio: {
      styleOverrides: {
        root: {
          padding: 6,
        },
      },
    },

    MuiFormControlLabel: {
      styleOverrides: {
        root: {
          marginLeft: -4,
          marginRight: 12,
        },
        label: {
          fontSize: "0.9rem",
          whiteSpace: "nowrap",
        },
      },
    },

    MuiAlert: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          alignItems: "center",
        },
      },
    },

    MuiDialog: {
      styleOverrides: {
        paper: {
          border: `1px solid ${border}`,
          backgroundImage:
            "linear-gradient(160deg, #233043 0%, #182334 100%)",
        },
      },
    },
  },
});


export default theme;
