import { motion } from "framer-motion";
import PropTypes from "prop-types";

const RADIUS = 54;
const CIRCUMFERENCE = 2 * Math.PI * RADIUS;

function getConfidenceColor(confidence) {
  if (confidence >= 0.75) return { stroke: "#16a34a", text: "text-green-600 dark:text-green-400", label: "High Confidence" };
  if (confidence >= 0.5) return { stroke: "#d97706", text: "text-amber-600 dark:text-amber-400", label: "Medium Confidence" };
  return { stroke: "#dc2626", text: "text-red-600 dark:text-red-400", label: "Low Confidence" };
}

export function ConfidenceMeter({ confidence }) {
  const percent = Math.round(confidence * 100);
  const { stroke, text, label } = getConfidenceColor(confidence);
  const offset = CIRCUMFERENCE - (confidence * CIRCUMFERENCE);

  return (
    <div className="flex flex-col items-center gap-2">
      <div className="relative h-32 w-32">
        <svg viewBox="0 0 120 120" className="h-full w-full -rotate-90">
          <circle
            cx="60"
            cy="60"
            r={RADIUS}
            fill="none"
            strokeWidth="10"
            className="stroke-slate-100 dark:stroke-slate-800"
          />
          <motion.circle
            cx="60"
            cy="60"
            r={RADIUS}
            fill="none"
            stroke={stroke}
            strokeWidth="10"
            strokeLinecap="round"
            strokeDasharray={CIRCUMFERENCE}
            initial={{ strokeDashoffset: CIRCUMFERENCE }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 0.8, ease: "easeOut" }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-2xl font-bold text-slate-900 dark:text-white">{percent}%</span>
        </div>
      </div>
      <span className={`text-xs font-medium ${text}`}>{label}</span>
    </div>
  );
}

ConfidenceMeter.propTypes = {
  confidence: PropTypes.number.isRequired,
};