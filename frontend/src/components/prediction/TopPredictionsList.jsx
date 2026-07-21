import { motion } from "framer-motion";
import PropTypes from "prop-types";

export function TopPredictionsList({ predictions }) {
  if (!predictions?.length) return null;

  return (
    <div className="space-y-3">
      {predictions.map((prediction, index) => (
        <div key={`${prediction.label}-${index}`}>
          <div className="mb-1 flex items-center justify-between text-sm">
            <span className="font-medium text-slate-700 dark:text-slate-200">
              {index + 1}. {prediction.label}
            </span>
            <span className="text-slate-400">{Math.round(prediction.confidence * 100)}%</span>
          </div>
          <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-100 dark:bg-slate-800">
            <motion.div
              className="h-full rounded-full bg-brand-gradient"
              initial={{ width: 0 }}
              animate={{ width: `${prediction.confidence * 100}%` }}
              transition={{ duration: 0.6, delay: index * 0.1, ease: "easeOut" }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

TopPredictionsList.propTypes = {
  predictions: PropTypes.arrayOf(
    PropTypes.shape({
      label: PropTypes.string.isRequired,
      crop_type: PropTypes.string,
      confidence: PropTypes.number.isRequired,
    })
  ),
};