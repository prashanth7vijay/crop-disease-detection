import apiClient from "./apiClient";

export async function getHistory({ page = 1, limit = 10 } = {}) {
  const response = await apiClient.get("/history", { params: { page, limit } });
  return response.data;
}

export async function searchHistory({ diseaseName, cropType, page = 1, limit = 10 } = {}) {
  const params = { page, limit };
  if (diseaseName) params.diseaseName = diseaseName;
  if (cropType) params.cropType = cropType;

  const response = await apiClient.get("/history/search", { params });
  return response.data;
}

export async function getPredictionDetail(predictionId) {
  const response = await apiClient.get(`/history/${predictionId}`);
  return response.data;
}

export async function deletePrediction(predictionId) {
  await apiClient.delete(`/history/${predictionId}`);
}