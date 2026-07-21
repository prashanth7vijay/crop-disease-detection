import { CLOUDINARY_CLOUD_NAME, CLOUDINARY_UPLOAD_PRESET } from "../constants/config";

export function uploadImageToCloudinary(file, uid, onProgress) {
  return new Promise((resolve, reject) => {
    if (!CLOUDINARY_CLOUD_NAME || !CLOUDINARY_UPLOAD_PRESET) {
      reject(
        new Error(
          "Cloudinary is not configured. Set VITE_CLOUDINARY_CLOUD_NAME and " +
            "VITE_CLOUDINARY_UPLOAD_PRESET in your environment."
        )
      );
      return;
    }

    const uploadUrl = `https://api.cloudinary.com/v1_1/${CLOUDINARY_CLOUD_NAME}/image/upload`;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("upload_preset", CLOUDINARY_UPLOAD_PRESET);
    formData.append("folder", `uploads/${uid}`);

    const xhr = new XMLHttpRequest();
    xhr.open("POST", uploadUrl);

    xhr.upload.onprogress = (event) => {
      if (onProgress && event.lengthComputable) {
        const percent = Math.round((event.loaded / event.total) * 100);
        onProgress(percent);
      }
    };

    xhr.onload = () => {
      if (xhr.status >= 200 && xhr.status < 300) {
        try {
          const response = JSON.parse(xhr.responseText);
          resolve({ imageUrl: response.secure_url, publicId: response.public_id });
        } catch {
          reject(new Error("Received an unexpected response from Cloudinary."));
        }
      } else {
        let message = "Failed to upload image to Cloudinary.";
        try {
          const errorBody = JSON.parse(xhr.responseText);
          message = errorBody?.error?.message || message;
        } catch {
          // Response body wasn't JSON — fall back to the generic message.
        }
        reject(new Error(message));
      }
    };

    xhr.onerror = () => {
      reject(new Error("Network error while uploading image to Cloudinary."));
    };

    xhr.send(formData);
  });
}