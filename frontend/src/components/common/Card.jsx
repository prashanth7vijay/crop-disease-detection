import { motion } from "framer-motion";
import PropTypes from "prop-types";
import clsx from "clsx";

export function Card({ hoverable = false, glass = false, className, children, ...rest }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
      whileHover={hoverable ? { y: -3 } : undefined}
      className={clsx(
        "rounded-2xl p-6",
        glass
          ? "glass-panel"
          : "bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-800 shadow-soft dark:shadow-soft-dark",
        hoverable && "transition-shadow hover:shadow-lg cursor-pointer",
        className
      )}
      {...rest}
    >
      {children}
    </motion.div>
  );
}

Card.propTypes = {
  hoverable: PropTypes.bool,
  glass: PropTypes.bool,
  className: PropTypes.string,
  children: PropTypes.node,
};