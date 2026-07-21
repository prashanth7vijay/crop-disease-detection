import { useEffect, useState } from "react";
import PropTypes from "prop-types";
import { FiSearch, FiX } from "react-icons/fi";

import { useDebounce } from "../../hooks/useDebounce";

/**
 * @param {Object} props
 * @param {(term: string) => void} props.onSearch
 * @param {string} [props.placeholder="Search..."]
 */
export function SearchBar({ onSearch, placeholder = "Search..." }) {
  const [term, setTerm] = useState("");
  const debouncedTerm = useDebounce(term, 400);

  useEffect(() => {
    onSearch(debouncedTerm.trim());
  }, [debouncedTerm]);

  return (
    <div className="relative w-full max-w-sm">
      <FiSearch
        className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400"
        size={16}
        aria-hidden="true"
      />
      <input
        type="text"
        value={term}
        onChange={(event) => setTerm(event.target.value)}
        placeholder={placeholder}
        aria-label={placeholder}
        className="w-full rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 pl-10 pr-9 py-2.5 text-sm text-slate-900 dark:text-slate-100 placeholder:text-slate-400 focus:border-brand-500"
      />
      {term && (
        <button
          type="button"
          aria-label="Clear search"
          onClick={() => setTerm("")}
          className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300"
        >
          <FiX size={16} />
        </button>
      )}
    </div>
  );
}

SearchBar.propTypes = {
  onSearch: PropTypes.func.isRequired,
  placeholder: PropTypes.string,
};