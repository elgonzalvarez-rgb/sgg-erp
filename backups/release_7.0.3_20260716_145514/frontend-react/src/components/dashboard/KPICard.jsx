import {
    Card,
    CardContent,
    Typography,
    Box,
} from "@mui/material";

export default function KPICard({
    title,
    value,
    icon,
    color,
}) {

    return (

        <Card
            elevation={3}
            sx={{
                borderRadius:4
            }}
        >

            <CardContent>

                <Box
                    display="flex"
                    justifyContent="space-between"
                    alignItems="center"
                >

                    <Box>

                        <Typography
                            color="text.secondary"
                            variant="body2"
                        >
                            {title}
                        </Typography>

                        <Typography
                            variant="h4"
                            fontWeight="bold"
                        >
                            {value}
                        </Typography>

                    </Box>

                    <Box
                        sx={{
                            color
                        }}
                    >
                        {icon}
                    </Box>

                </Box>

            </CardContent>

        </Card>

    );

}