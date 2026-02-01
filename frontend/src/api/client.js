import axios from 'axios';

// Create an Axios instance with default config
const client = axios.create({
    baseURL: import.meta.env.VITE_API_URL ? `${import.meta.env.VITE_API_URL}/api/` : 'http://localhost:8000/api/',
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
    // For this demo, let's assume we are logged in as 'alice' (seeded user).
    // If that fails, we'd add a login page.
    config.auth = {
        username: 'alice',
        password: 'password'
    };
    return config;
});

export default client;
