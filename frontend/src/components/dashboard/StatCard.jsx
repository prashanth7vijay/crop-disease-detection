import { memo } from "react";
import { motion } from "framer-motion";
import PropTypes from "prop-types";

import { Card } from "../common/Card";

/**
 * @param {Object} props
 * @param {React.ReactNode} props.icon
 * @param {string} props.label
 * @param {string | number} props.value
 * @param {string} [props.accentClassName]
 */
function StatCardComponent({
  icon,
  label,
  value,
  accentClassName = "bg-brand-50 dark:bg-brand-900/30 text-brand-600 dark:text-brand-400",
}) {
  return (
    <Card>
      <div className="flex items-center gap-4">
        <div className={`flex h-12 w-12 items-center justify-center rounded-xl ${accentClassName}`}>
          {icon}
        </div>
        <div>
          <p className="text-sm text-slate-500 dark:text-slate-400">{label}</p>
          <motion.p
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
            className="text-2xl font-bold text-slate-900 dark:text-white"
          >
            {value}
          </motion.p>
        </div>
      </div>
    </Card>
  );
}

StatCardComponent.propTypes = {
  icon: PropTypes.node.isRequired,
  label: PropTypes.string.isRequired,
  value: PropTypes.oneOfType([PropTypes.string, PropTypes.number]).isRequired,
  accentClassName: PropTypes.string,
};

export const StatCard = memo(StatCardComponent);