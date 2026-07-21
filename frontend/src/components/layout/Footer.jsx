import { Link } from "react-router-dom";

import { ROUTES } from "../../constants/routes";

const FOOTER_LINKS = {
  Product: [
    { label: "Dashboard", to: ROUTES.DASHBOARD },
    { label: "Upload", to: ROUTES.UPLOAD },
  ],
  Company: [
    { label: "About", to: ROUTES.ABOUT },
    { label: "Contact", to: ROUTES.CONTACT },
  ],
  Support: [{ label: "FAQ", to: ROUTES.FAQ }],
};

export function Footer() {
  return (
    <footer className="border-t border-slate-100 dark:border-slate-800 bg-white dark:bg-surface-dark">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 gap-8 md:grid-cols-4">
          <div className="col-span-2 md:col-span-1">
            <div className="flex items-center gap-2 text-lg font-bold text-slate-900 dark:text-white">
              <span className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-gradient text-white text-sm">
                🌿
              </span>
              CropCare AI
            </div>
            <p className="mt-3 text-sm text-slate-500 dark:text-slate-400">
              Instant, AI-powered crop disease detection to help farmers act
              before it spreads.
            </p>
          </div>

          {Object.entries(FOOTER_LINKS).map(([heading, links]) => (
            <div key={heading}>
              <h4 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
                {heading}
              </h4>
              <ul className="mt-3 space-y-2">
                {links.map((link) => (
                  <li key={link.to}>
                    <Link
                      to={link.to}
                      className="text-sm text-slate-500 dark:text-slate-400 hover:text-brand-600 dark:hover:text-brand-400"
                    >
                      {link.label}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="mt-10 border-t border-slate-100 dark:border-slate-800 pt-6 text-center text-xs text-slate-400 dark:text-slate-500">
          &copy; {new Date().getFullYear()} CropCare AI. Built as an academic
          final-year engineering project. Not a substitute for professional
          agronomic advice.
        </div>
      </div>
    </footer>
  );
}