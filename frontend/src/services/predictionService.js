import apiClient from "./apiClient";

export async function predictDisease({ imageStoragePath, imageUrl, cropHint }) {
  const response = await apiClient.post("/predict", {
    imageStoragePath,
    imageUrl,
    cropHint,
  });
  return response.data;
}