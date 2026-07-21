import { forwardRef, useId } from "react";
import PropTypes from "prop-types";
import clsx from "clsx";

export const Input = forwardRef(function Input(
  { label, error, leftIcon, rightElement, className, ...rest },
  ref
) {
  const generatedId = useId();
  const inputId = rest.id || generatedId;
  const errorId = `${inputId}-error`;

  return (
    <div className="w-full">
      <label
        htmlFor={inputId}
        className="block text-sm font-medium text-slate-700 dark:text-slate-300 mb-1.5"
      >
        {label}
      </label>
      <div className="relative">
        {leftIcon && (
          <span className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 dark:text-slate-500">
            {leftIcon}
          </span>
        )}
        <input
          ref={ref}
          id={inputId}
          aria-invalid={Boolean(error)}
          aria-describedby={error ? errorId : undefined}
          className={clsx(
            "w-full rounded-xl border bg-white dark:bg-slate-900",
            "text-slate-900 dark:text-slate-100 placeholder:text-slate-400",
            "px-4 py-2.5 text-sm transition-colors duration-150",
            leftIcon && "pl-11",
            rightElement && "pr-11",
            error
              ? "border-red-400 focus:border-red-500"
              : "border-slate-300 dark:border-slate-700 focus:border-brand-500",
            className
          )}
          {...rest}
        />
        {rightElement && (
          <span className="absolute right-3 top-1/2 -translate-y-1/2">
            {rightElement}
          </span>
        )}
      </div>
      {error && (
        <p id={errorId} role="alert" className="mt-1.5 text-sm text-red-500">
          {error}
        </p>
      )}
    </div>
  );
});

Input.propTypes = {
  label: PropTypes.string.isRequired,
  error: PropTypes.string,
  leftIcon: PropTypes.node,
  rightElement: PropTypes.node,
  className: PropTypes.string,
};