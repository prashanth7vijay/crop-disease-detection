import { NavLink } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import clsx from "clsx";
import {
  FiGrid,
  FiUpload,
  FiClock,
  FiUser,
  FiLogOut,
  FiX,
} from "react-icons/fi";
import PropTypes from "prop-types";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";

const NAV_ITEMS = [
  { label: "Dashboard", to: ROUTES.DASHBOARD, icon: FiGrid },
  { label: "Upload", to: ROUTES.UPLOAD, icon: FiUpload },
  { label: "History", to: ROUTES.HISTORY, icon: FiClock },
  { label: "Profile", to: ROUTES.PROFILE, icon: FiUser },
];

function SidebarContent({ onNavigate }) {
  const { currentUser, logout } = useAuth();

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-2 px-5 py-5 text-lg font-bold text-slate-900 dark:text-white">
        <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-white text-sm">
          🌿
        </span>
        CropCare AI
      </div>

      <nav className="flex-1 space-y-1 px-3" aria-label="Dashboard navigation">
        {NAV_ITEMS.map(({ label, to, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onNavigate}
            className={({ isActive }) =>
              clsx(
                "flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? "bg-brand-50 dark:bg-brand-900/30 text-brand-700 dark:text-brand-300"
                  : "text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
              )
            }
          >
            <Icon size={18} />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-slate-100 dark:border-slate-800 p-4">
        <div className="mb-3 flex items-center gap-3 px-1">
          <div className="flex h-9 w-9 items-center justify-center rounded-full bg-brand-gradient text-sm font-semibold text-white">
            {(currentUser?.displayName || currentUser?.email || "?").charAt(0).toUpperCase()}
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-medium text-slate-900 dark:text-slate-100">
              {currentUser?.displayName || "Farmer"}
            </p>
            <p className="truncate text-xs text-slate-500 dark:text-slate-400">
              {currentUser?.email}
            </p>
          </div>
        </div>
        <button
          type="button"
          onClick={logout}
          className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20"
        >
          <FiLogOut size={18} />
          Log Out
        </button>
      </div>
    </div>
  );
}

SidebarContent.propTypes = {
  onNavigate: PropTypes.func,
};

/**
 * @param {Object} props
 * @param {boolean} props.isOpen - Mobile drawer open state.
 * @param {() => void} props.onClose - Closes the mobile drawer.
 */
export function Sidebar({ isOpen, onClose }) {
  return (
    <>
      {/* Persistent desktop sidebar */}
      <aside className="hidden md:flex md:w-64 md:flex-col md:border-r md:border-slate-100 dark:md:border-slate-800 md:bg-white dark:md:bg-slate-900">
        <SidebarContent />
      </aside>

      {/* Mobile drawer */}
      <AnimatePresence>
        {isOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-40 bg-slate-900/50 md:hidden"
              onClick={onClose}
              aria-hidden="true"
            />
            <motion.aside
              initial={{ x: "-100%" }}
              animate={{ x: 0 }}
              exit={{ x: "-100%" }}
              transition={{ duration: 0.25, ease: "easeOut" }}
              className="fixed inset-y-0 left-0 z-50 w-72 bg-white dark:bg-slate-900 md:hidden"
            >
              <button
                type="button"
                onClick={onClose}
                aria-label="Close menu"
                className="absolute right-3 top-3 rounded-lg p-2 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <FiX size={20} />
              </button>
              <SidebarContent onNavigate={onClose} />
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </>
  );
}

Sidebar.propTypes = {
  isOpen: PropTypes.bool.isRequired,
  onClose: PropTypes.func.isRequired,
};