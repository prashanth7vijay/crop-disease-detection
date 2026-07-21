import apiClient from "./apiClient";

export async function getBackendProfile() {
  const response = await apiClient.get("/auth/profile");
  return response.data;
}