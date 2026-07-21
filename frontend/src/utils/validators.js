import { ALLOWED_IMAGE_TYPES, MAX_UPLOAD_SIZE_BYTES, MAX_UPLOAD_SIZE_MB } from "../constants/config";

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * @param {string} email
 * @returns {string | null}
 */
export function validateEmail(email) {
  if (!email || !email.trim()) return "Email is required.";
  if (!EMAIL_REGEX.test(email.trim())) return "Please enter a valid email address.";
  return null;
}

export function validatePassword(password) {
  if (!password) return "Password is required.";
  if (password.length < 6) return "Password must be at least 6 characters.";
  return null;
}

export function validateConfirmPassword(password, confirmPassword) {
  if (!confirmPassword) return "Please confirm your password.";
  if (password !== confirmPassword) return "Passwords do not match.";
  return null;
}

export function validateDisplayName(displayName) {
  if (!displayName || !displayName.trim()) return "Name is required.";
  if (displayName.trim().length < 2) return "Name must be at least 2 characters.";
  return null;
}

export function validateImageFile(file) {
  if (!file) return "Please select an image.";

  if (!ALLOWED_IMAGE_TYPES.includes(file.type)) {
    return "Unsupported file type. Please upload a JPG or PNG image.";
  }

  if (file.size > MAX_UPLOAD_SIZE_BYTES) {
    return `Image is too large. Maximum size is ${MAX_UPLOAD_SIZE_MB}MB.`;
  }

  return null;
}