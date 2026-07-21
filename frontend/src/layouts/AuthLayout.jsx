import { Link, Outlet } from "react-router-dom";
import { motion } from "framer-motion";

import { ROUTES } from "../constants/routes";
import { ThemeToggle } from "../components/layout/ThemeToggle";

export function AuthLayout() {
  return (
    <div className="relative flex min-h-screen items-center justify-center overflow-hidden bg-slate-50 dark:bg-surface-dark px-4 py-12">
      {/* Decorative gradient blobs — purely visual, aria-hidden */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -top-24 -left-24 h-96 w-96 rounded-full bg-brand-300/30 dark:bg-brand-700/20 blur-3xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -bottom-24 -right-24 h-96 w-96 rounded-full bg-purple-300/30 dark:bg-purple-700/20 blur-3xl"
      />

      <div className="absolute right-4 top-4">
        <ThemeToggle />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.35, ease: "easeOut" }}
        className="relative w-full max-w-md"
      >
        <Link
          to={ROUTES.HOME}
          className="mb-8 flex items-center justify-center gap-2 text-lg font-bold text-slate-900 dark:text-white"
        >
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-white text-sm">
            🌿
          </span>
          CropCare AI
        </Link>

        <div className="rounded-2xl border border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-900 p-8 shadow-soft dark:shadow-soft-dark">
          <Outlet />
        </div>
      </motion.div>
    </div>
  );
}