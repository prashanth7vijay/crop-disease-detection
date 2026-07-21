import PropTypes from "prop-types";
import clsx from "clsx";

/**
 * @param {Object} props
 * @param {string} [props.width="100%"]
 * @param {string} [props.height="1rem"]
 * @param {string} [props.className]
 */
export function Skeleton({ width = "100%", height = "1rem", className }) {
  return (
    <div
      className={clsx("skeleton", className)}
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}

Skeleton.propTypes = {
  width: PropTypes.string,
  height: PropTypes.string,
  className: PropTypes.string,
};

/** A skeleton placeholder matching the shape of a dashboard/prediction Card. */
export function SkeletonCard() {
  return (
    <div className="rounded-2xl p-6 bg-white dark:bg-slate-900 border border-slate-100 dark:border-slate-800 shadow-soft space-y-4">
      <Skeleton width="40%" height="0.875rem" />
      <Skeleton width="60%" height="1.75rem" />
      <Skeleton width="100%" height="0.75rem" />
    </div>
  );
}

export function SkeletonTableRow() {
  return (
    <div className="flex items-center gap-4 p-4 border-b border-slate-100 dark:border-slate-800">
      <Skeleton width="3rem" height="3rem" className="rounded-xl shrink-0" />
      <div className="flex-1 space-y-2">
        <Skeleton width="40%" height="0.875rem" />
        <Skeleton width="25%" height="0.75rem" />
      </div>
      <Skeleton width="4rem" height="1.5rem" className="rounded-full" />
    </div>
  );
}