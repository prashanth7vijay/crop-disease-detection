import axios from "axios";
import toast from "react-hot-toast";

import { API_BASE_URL } from "../constants/config";
import { getCurrentUserIdToken } from "../firebase/authService";

const MAX_RETRIES = 2;
const RETRY_DELAY_MS = 800;

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 20000,
});


apiClient.interceptors.request.use(async (config) => {
  const token = await getCurrentUserIdToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});


function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}


function isRetryable(error) {
  if (!error.response) return true; // network error / timeout
  return error.response.status >= 500;
}

apiClient.interceptors.response.use(
  (response) => response.data,
  async (error) => {
    const config = error.config || {};
    config.__retryCount = config.__retryCount || 0;

    if (isRetryable(error) && config.__retryCount < MAX_RETRIES) {
      config.__retryCount += 1;
      await delay(RETRY_DELAY_MS * config.__retryCount);
      return apiClient(config);
    }

    const status = error.response?.status;
    const backendMessage = error.response?.data?.message;

    if (status === 401) {
      toast.error("Your session has expired. Please log in again.");
      const { logout } = await import("../firebase/authService");
      logout().catch(() => {});
    } else if (status === 403) {
      toast.error(backendMessage || "You don't have permission to do that.");
    } else if (status === 404) {
      toast.error(backendMessage || "The requested item could not be found.");
    } else if (status === 422) {
      toast.error(backendMessage || "Please check your input and try again.");
    } else if (status >= 500) {
      toast.error("Something went wrong on our end. Please try again shortly.");
    } else if (!error.response) {
      toast.error("Network error — please check your internet connection.");
    }

    return Promise.reject(error);
  }
);

export default apiClient;