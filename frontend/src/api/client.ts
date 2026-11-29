import axios from "axios";

const client = axios.create({
    baseURL: "https://incurably-untouched-raccoon.cloudpub.ru:443",
});

client.interceptors.request.use((config) => {
    const token = localStorage.getItem("token");
    if (token) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export default client;