import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { FiArrowLeft } from "react-icons/fi";

import { ROUTES } from "../../constants/routes";
import { Button } from "../../components/common/Button";

export default function NotFoundPage() {
  return (
    <div className="flex min-h-[70vh] flex-col items-center justify-center px-4 text-center">
      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.4 }}
        className="text-8xl font-extrabold bg-brand-gradient bg-clip-text text-transparent"
      >
        404
      </motion.div>
      <h1 className="mt-4 text-2xl font-bold text-slate-900 dark:text-white">
        This page took a wrong turn
      </h1>
      <p className="mt-2 max-w-sm text-slate-500 dark:text-slate-400">
        The page you&apos;re looking for doesn&apos;t exist or may have been moved.
      </p>
      <Link to={ROUTES.HOME} className="mt-6">
        <Button variant="primary" leftIcon={<FiArrowLeft size={16} />}>
          Back to Home
        </Button>
      </Link>
    </div>
  );
}