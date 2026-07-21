import { Link } from "react-router-dom";
import { format } from "date-fns";
import { FiTrash2 } from "react-icons/fi";
import PropTypes from "prop-types";
import { memo } from "react";

import { ROUTES } from "../../constants/routes";

function getConfidenceBadgeClasses(confidence) {
  if (confidence >= 0.75) return "bg-green-50 text-green-700 dark:bg-green-900/30 dark:text-green-400";
  if (confidence >= 0.5) return "bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-400";
  return "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-400";
}

/**
 * @param {Object} props
 * @param {Object} props.item - A prediction history list item.
 * @param {(item: Object) => void} [props.onDeleteClick] - Omit to hide the delete button (e.g., Dashboard's recent list, which isn't the place for destructive actions).
 */
function HistoryCardComponent({ item, onDeleteClick }) {
  return (
    <div className="flex items-center gap-4 rounded-2xl border border-slate-100 dark:border-slate-800 bg-white dark:bg-slate-900 p-4 transition-shadow hover:shadow-soft">
      <Link to={ROUTES.predictionResult(item.predictionId)} className="shrink-0">
        <img
          src={item.imageUrl}
          alt={item.diseaseName}
          className="h-16 w-16 rounded-xl object-cover"
        />
      </Link>

      <Link to={ROUTES.predictionResult(item.predictionId)} className="min-w-0 flex-1">
        <p className="truncate font-medium text-slate-900 dark:text-slate-100">
          {item.diseaseName}
        </p>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          {item.cropType} &middot; {item.createdAt && format(new Date(item.createdAt), "MMM d, yyyy")}
        </p>
      </Link>

      <span
        className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-medium ${getConfidenceBadgeClasses(
          item.confidence
        )}`}
      >
        {Math.round(item.confidence * 100)}%
      </span>

      {onDeleteClick && (
        <button
          type="button"
          onClick={() => onDeleteClick(item)}
          aria-label={`Delete prediction for ${item.diseaseName}`}
          className="shrink-0 rounded-lg p-2 text-slate-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-900/20 dark:hover:text-red-400"
        >
          <FiTrash2 size={16} />
        </button>
      )}
    </div>
  );
}

HistoryCardComponent.propTypes = {
  item: PropTypes.shape({
    predictionId: PropTypes.string.isRequired,
    imageUrl: PropTypes.string,
    diseaseName: PropTypes.string,
    cropType: PropTypes.string,
    confidence: PropTypes.number,
    createdAt: PropTypes.string,
  }).isRequired,
  onDeleteClick: PropTypes.func,
};

export const HistoryCard = memo(HistoryCardComponent);