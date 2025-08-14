import axios from 'axios';

const baseURL = process.env.REACT_APP_API_BASE || 'http://localhost:8000';

export const api = axios.create({ baseURL });

// Attach bearer token from Keycloak if present
api.interceptors.request.use((config) => {
  const token = (window as any).__kc_token as string | undefined;
  if (token) {
    config.headers = config.headers || {};
    (config.headers as any).Authorization = `Bearer ${token}`;
  }
  return config;
});


