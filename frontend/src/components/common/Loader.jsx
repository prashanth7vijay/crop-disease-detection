import PropTypes from "prop-types";
import clsx from "clsx";

const SIZE_PX = { sm: 20, md: 32, lg: 48 };

export function Loader({ size = "md", fullPage = false, label = "Loading..." }) {
  const dimension = SIZE_PX[size];

  const spinner = (
    <div role="status" className="inline-flex flex-col items-center gap-3">
      <svg
        className="animate-spin text-brand-600"
        width={dimension}
        height={dimension}
        viewBox="0 0 24 24"
        fill="none"
        aria-hidden="true"
      >
        <circle
          className="opacity-25"
          cx="12"
          cy="12"
          r="10"
          stroke="currentColor"
          strokeWidth="4"
        />
        <path
          className="opacity-90"
          fill="currentColor"
          d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
        />
      </svg>
      <span className="sr-only">{label}</span>
    </div>
  );

  if (!fullPage) return spinner;

  return (
    <div className={clsx("flex items-center justify-center w-full min-h-[60vh]")}>
      {spinner}
    </div>
  );
}

Loader.propTypes = {
  size: PropTypes.oneOf(["sm", "md", "lg"]),
  fullPage: PropTypes.bool,
  label: PropTypes.string,
};