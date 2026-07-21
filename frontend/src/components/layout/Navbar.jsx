import { useEffect, useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { AnimatePresence, motion } from "framer-motion";
import { FiMenu, FiX } from "react-icons/fi";
import clsx from "clsx";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import { Button } from "../common/Button";
import { ThemeToggle } from "./ThemeToggle";

const NAV_LINKS = [
  { label: "Home", to: ROUTES.HOME },
  { label: "About", to: ROUTES.ABOUT },
  { label: "FAQ", to: ROUTES.FAQ },
  { label: "Contact", to: ROUTES.CONTACT },
];

export function Navbar() {
  const { isAuthenticated } = useAuth();
  const [isScrolled, setIsScrolled] = useState(false);
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);

  useEffect(() => {
    function handleScroll() {
      setIsScrolled(window.scrollY > 8);
    }
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <header
      className={clsx(
        "sticky top-0 z-40 transition-all duration-300",
        isScrolled
          ? "glass-panel shadow-soft dark:shadow-soft-dark"
          : "bg-transparent"
      )}
    >
      <nav className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6 lg:px-8" aria-label="Main navigation">
        <Link to={ROUTES.HOME} className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-white text-sm">
            🌿
          </span>
          CropCare AI
        </Link>

        <div className="hidden md:flex md:items-center md:gap-8">
          {NAV_LINKS.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              className={({ isActive }) =>
                clsx(
                  "text-sm font-medium transition-colors",
                  isActive
                    ? "text-brand-600 dark:text-brand-400"
                    : "text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white"
                )
              }
            >
              {link.label}
            </NavLink>
          ))}
        </div>

        <div className="hidden md:flex md:items-center md:gap-3">
          <ThemeToggle />
          {isAuthenticated ? (
            <Link to={ROUTES.DASHBOARD}>
              <Button variant="primary" size="sm">Go to Dashboard</Button>
            </Link>
          ) : (
            <>
              <Link to={ROUTES.LOGIN}>
                <Button variant="ghost" size="sm">Log In</Button>
              </Link>
              <Link to={ROUTES.REGISTER}>
                <Button variant="primary" size="sm">Get Started</Button>
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          className="flex items-center justify-center rounded-lg p-2 text-slate-600 dark:text-slate-300 md:hidden"
          aria-label={isMobileMenuOpen ? "Close menu" : "Open menu"}
          aria-expanded={isMobileMenuOpen}
          onClick={() => setIsMobileMenuOpen((prev) => !prev)}
        >
          {isMobileMenuOpen ? <FiX size={22} /> : <FiMenu size={22} />}
        </button>
      </nav>

      <AnimatePresence>
        {isMobileMenuOpen && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.25 }}
            className="overflow-hidden md:hidden glass-panel"
          >
            <div className="flex flex-col gap-1 px-4 pb-4">
              {NAV_LINKS.map((link) => (
                <NavLink
                  key={link.to}
                  to={link.to}
                  onClick={() => setIsMobileMenuOpen(false)}
                  className="rounded-lg px-3 py-2.5 text-sm font-medium text-slate-700 dark:text-slate-200 hover:bg-white/50 dark:hover:bg-white/5"
                >
                  {link.label}
                </NavLink>
              ))}
              <div className="mt-2 flex items-center gap-3 px-3">
                <ThemeToggle />
                {isAuthenticated ? (
                  <Link to={ROUTES.DASHBOARD} className="flex-1">
                    <Button variant="primary" fullWidth size="sm">Go to Dashboard</Button>
                  </Link>
                ) : (
                  <div className="flex flex-1 gap-2">
                    <Link to={ROUTES.LOGIN} className="flex-1">
                      <Button variant="outline" fullWidth size="sm">Log In</Button>
                    </Link>
                    <Link to={ROUTES.REGISTER} className="flex-1">
                      <Button variant="primary" fullWidth size="sm">Sign Up</Button>
                    </Link>
                  </div>
                )}
              </div>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
}