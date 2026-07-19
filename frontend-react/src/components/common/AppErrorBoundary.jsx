import { Component } from "react";
import { Box, Button, Card, CardContent, Stack, Typography } from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import RestartAltIcon from "@mui/icons-material/RestartAlt";
import logo from "../../assets/sgg-logo.png";

export default class AppErrorBoundary extends Component {
  state = { hasError: false, error: null };
  static getDerivedStateFromError(error) { return { hasError: true, error }; }
  componentDidCatch(error, info) { console.error("SGG render error", error, info); }
  resetApplication = () => {
    Object.keys(localStorage).filter((key) => key.startsWith("sgg_ux_")).forEach((key) => localStorage.removeItem(key));
    window.location.reload();
  };
  render() {
    if (!this.state.hasError) return this.props.children;
    return (
      <Stack sx={{ minHeight:"100vh", alignItems:"center", justifyContent:"center", px:2, py:4,
        backgroundImage:"radial-gradient(circle at 50% 35%,rgba(25,118,210,.16),transparent 36%),linear-gradient(145deg,#0b1421,#111f31)" }}>
        <Card sx={{ width:"100%", maxWidth:620, textAlign:"center" }}>
          <CardContent sx={{ py:{xs:4,md:5} }}>
            <Box component="img" src={logo} alt="SGG" sx={{ width:112,height:112,objectFit:"contain",borderRadius:"50%",bgcolor:"#fff",boxShadow:"0 16px 36px rgba(0,0,0,.28)" }} />
            <Typography variant="h4" sx={{ mt:2.5,fontWeight:900 }}>SGG no pudo mostrar esta pantalla</Typography>
            <Typography color="text.secondary" sx={{ mt:1,maxWidth:500,mx:"auto",lineHeight:1.6 }}>
              La información permanece segura. Recarga la aplicación o restaura únicamente la personalización visual.
            </Typography>
            {import.meta.env.DEV && this.state.error && (
              <Box component="pre" sx={{ mt:2,p:1.5,maxHeight:150,overflow:"auto",textAlign:"left",whiteSpace:"pre-wrap",overflowWrap:"anywhere",borderRadius:1.5,bgcolor:"rgba(0,0,0,.25)",color:"error.light",fontSize:".76rem" }}>
                {String(this.state.error?.message || this.state.error)}
              </Box>
            )}
            <Stack direction={{xs:"column",sm:"row"}} gap={1} sx={{ justifyContent: "center", mt:3}}>
              <Button variant="contained" startIcon={<RefreshIcon/>} onClick={() => window.location.reload()}>Recargar SGG</Button>
              <Button variant="outlined" startIcon={<RestartAltIcon/>} onClick={this.resetApplication}>Restaurar interfaz</Button>
            </Stack>
          </CardContent>
        </Card>
      </Stack>
    );
  }
}
