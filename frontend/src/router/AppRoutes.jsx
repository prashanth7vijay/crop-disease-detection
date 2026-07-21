import { lazy, Suspense } from "react";
import { Route, Routes } from "react-router-dom";

import { ROUTES } from "../constants/routes";
import { MarketingLayout } from "../layouts/MarketingLayout";
import { AuthLayout } from "../layouts/AuthLayout";
import { DashboardLayout } from "../layouts/DashboardLayout";
import { ProtectedRoute } from "./ProtectedRoute";
import { GuestRoute } from "./GuestRoute";
import { Loader } from "../components/common/Loader";

const LandingPage = lazy(() => import("../pages/marketing/LandingPage"));
const AboutPage = lazy(() => import("../pages/marketing/AboutPage"));
const ContactPage = lazy(() => import("../pages/marketing/ContactPage"));
const FAQPage = lazy(() => import("../pages/marketing/FAQPage"));
const NotFoundPage = lazy(() => import("../pages/marketing/NotFoundPage"));

const LoginPage = lazy(() => import("../pages/auth/LoginPage"));
const RegisterPage = lazy(() => import("../pages/auth/RegisterPage"));
const ForgotPasswordPage = lazy(() => import("../pages/auth/ForgotPasswordPage"));

const DashboardPage = lazy(() => import("../pages/dashboard/DashboardPage"));
const UploadPage = lazy(() => import("../pages/dashboard/UploadPage"));
const PredictionResultPage = lazy(() => import("../pages/dashboard/PredictionResultPage"));
const HistoryPage = lazy(() => import("../pages/dashboard/HistoryPage"));
const ProfilePage = lazy(() => import("../pages/dashboard/ProfilePage"));

function withSuspense(element) {
  return <Suspense fallback={<Loader fullPage />}>{element}</Suspense>;
}

export function AppRoutes() {
  return (
    <Routes>
      {/* Public marketing pages */}
      <Route element={<MarketingLayout />}>
        <Route path={ROUTES.HOME} element={withSuspense(<LandingPage />)} />
        <Route path={ROUTES.ABOUT} element={withSuspense(<AboutPage />)} />
        <Route path={ROUTES.CONTACT} element={withSuspense(<ContactPage />)} />
        <Route path={ROUTES.FAQ} element={withSuspense(<FAQPage />)} />
      </Route>

      {/* Public auth pages — redirect to dashboard if already logged in */}
      <Route element={<GuestRoute />}>
        <Route element={<AuthLayout />}>
          <Route path={ROUTES.LOGIN} element={withSuspense(<LoginPage />)} />
          <Route path={ROUTES.REGISTER} element={withSuspense(<RegisterPage />)} />
          <Route path={ROUTES.FORGOT_PASSWORD} element={withSuspense(<ForgotPasswordPage />)} />
        </Route>
      </Route>

      {/* Private dashboard pages — redirect to login if not authenticated */}
      <Route element={<ProtectedRoute />}>
        <Route element={<DashboardLayout />}>
          <Route path={ROUTES.DASHBOARD} element={withSuspense(<DashboardPage />)} />
          <Route path={ROUTES.UPLOAD} element={withSuspense(<UploadPage />)} />
          <Route path={ROUTES.PREDICTION_RESULT} element={withSuspense(<PredictionResultPage />)} />
          <Route path={ROUTES.HISTORY} element={withSuspense(<HistoryPage />)} />
          <Route path={ROUTES.PROFILE} element={withSuspense(<ProfilePage />)} />
        </Route>
      </Route>

      {/* 404 — matches anything not handled above, no layout chrome needed
          beyond the marketing shell so it still has a navbar to escape from */}
      <Route element={<MarketingLayout />}>
        <Route path="*" element={withSuspense(<NotFoundPage />)} />
      </Route>
    </Routes>
  );
}