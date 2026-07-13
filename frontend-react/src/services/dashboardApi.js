import axios from "axios";

const API = "http://127.0.0.1:8000";

export async function getDashboard() {

    const response = await axios.get(
        `${API}/dashboard`
    );

    return response.data;

}