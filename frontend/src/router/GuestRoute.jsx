import { Navigate, Outlet } from "react-router-dom";

import { ROUTES } from "../constants/routes";
import { useAuth } from "../hooks/useAuth";
import { Loader } from "../components/common/Loader";

export function GuestRoute() {
  const { isAuthenticated, authLoading } = useAuth();

  if (authLoading) {
    return <Loader fullPage label="Loading..." />;
  }

  if (isAuthenticated) {
    return <Navigate to={ROUTES.DASHBOARD} replace />;
  }

  return <Outlet />;
}