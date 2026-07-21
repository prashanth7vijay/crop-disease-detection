export const ROUTES = {
  HOME: "/",
  ABOUT: "/about",
  CONTACT: "/contact",
  FAQ: "/faq",

  LOGIN: "/login",
  REGISTER: "/register",
  FORGOT_PASSWORD: "/forgot-password",

  DASHBOARD: "/dashboard",
  UPLOAD: "/upload",
  PREDICTION_RESULT: "/prediction/:predictionId",
  predictionResult: (predictionId) => `/prediction/${predictionId}`,
  HISTORY: "/history",
  PROFILE: "/profile",

  NOT_FOUND: "/404",
};