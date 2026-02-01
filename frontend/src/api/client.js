import axios from 'axios';

// Create an Axios instance with default config
const client = axios.create({
    baseURL: 'http://localhost:8000/api/',
    timeout: 5000,
    headers: {
        'Content-Type': 'application/json',
    }
});

// Add a request interceptor to attach a hardcoded User Auth 
// (SIMULATION FOR ASSIGNMENT ONLY)
// In a real app, this would come from a real login flow token
client.interceptors.request.use((config) => {
    // We assume the backend is using Basic Auth or Session Auth 
    // mapped to a specific user for testing. 
    // For this demo, let's assume we are logged in as 'admin'.
    // NOTE: This requires the backend to accept Basic Auth or we need a login page.
    // For simplicity, we'll try basic auth with admin:admin
    // If that fails, we'd add a login page.
    config.auth = {
        username: 'admin',
        password: 'password123'
    };
    return config;
});

export default client;
