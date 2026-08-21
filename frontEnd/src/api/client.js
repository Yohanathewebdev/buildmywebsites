import axios from "axios";
import { getStoredToken } from "../utils/authStorage";

export const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  "https://buildmywebsites-production.up.railway.app"
).replace(/\/+$/, "");

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

api.interceptors.request.use((config) => {
  const token = getStoredToken();
  if (token) {
    config.headers.Authorization = `Token ${token}`;
  }
  return config;
});

export const endpoints = {
  services: "/api/services/",
  service: (id) => `/api/services/${id}/`,
  users: "/users/",
  user: (id) => `/users/${id}/`,
  register: "/users/register/",
  login: "/users/login/",
  toggleUser: (id) => `/admin/users/${id}/toggle/`,
  adminDashboard: "/admin/dashboard/",
  orders: "/orders/",
  myOrders: "/orders/my/",
  createOrder: "/orders/create/",
  order: (id) => `/orders/${id}/`,
  orderFeedback: "/orders/feedback/",
  adminFeedback: "/admin/feedback/",
};

// DRF endpoints answer either with a plain array or a paginated envelope.
export const toList = (data) => {
  if (Array.isArray(data)) return data;
  if (Array.isArray(data?.results)) return data.results;
  return [];
};

export default api;
