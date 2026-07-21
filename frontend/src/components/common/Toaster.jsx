import { Toaster as HotToaster } from "react-hot-toast";

import { useTheme } from "../../hooks/useTheme";

export function Toaster() {
  const { theme } = useTheme();
  const isDark = theme === "dark";

  return (
    <HotToaster
      position="top-right"
      toastOptions={{
        duration: 4000,
        style: {
          background: isDark ? "#1e2028" : "#ffffff",
          color: isDark ? "#f1f5f9" : "#0f172a",
          borderRadius: "0.75rem",
          border: `1px solid ${isDark ? "#2e3138" : "#e2e8f0"}`,
          boxShadow: "0 8px 24px -6px rgba(15, 23, 42, 0.12)",
          fontSize: "0.875rem",
          padding: "0.75rem 1rem",
        },
        success: { iconTheme: { primary: "#4f46e5", secondary: "#ffffff" } },
        error: { iconTheme: { primary: "#dc2626", secondary: "#ffffff" } },
      }}
    />
  );
}