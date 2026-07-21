import imageCompression from "browser-image-compression";

import { IMAGE_COMPRESSION_OPTIONS } from "../constants/config";

export async function compressImage(file) {
  try {
    const compressedBlob = await imageCompression(file, IMAGE_COMPRESSION_OPTIONS);
    return new File([compressedBlob], file.name, {
      type: compressedBlob.type || file.type,
      lastModified: Date.now(),
    });
  } catch (error) {
    console.warn("Image compression failed, uploading original file:", error);
    return file;
  }
}