import PropTypes from "prop-types";

import { SearchBar } from "../common/SearchBar";

const CROP_TYPE_OPTIONS = [
  "Apple", "Blueberry", "Cherry", "Corn", "Grape", "Orange", "Peach",
  "Pepper, Bell", "Potato", "Raspberry", "Soybean", "Squash", "Strawberry", "Tomato",
];

const SORT_OPTIONS = [
  { value: "newest", label: "Newest First" },
  { value: "oldest", label: "Oldest First" },
  { value: "confidence_high", label: "Highest Confidence" },
  { value: "confidence_low", label: "Lowest Confidence" },
];

export function FilterBar({ onSearch, cropFilter, onCropFilterChange, sortBy, onSortChange }) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <SearchBar onSearch={onSearch} placeholder="Search by disease name..." />

      <div className="flex gap-3">
        <select
          value={cropFilter}
          onChange={(event) => onCropFilterChange(event.target.value)}
          aria-label="Filter by crop type"
          className="rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 text-sm text-slate-700 dark:text-slate-200 focus:border-brand-500"
        >
          <option value="">All Crops</option>
          {CROP_TYPE_OPTIONS.map((crop) => (
            <option key={crop} value={crop}>{crop}</option>
          ))}
        </select>

        <select
          value={sortBy}
          onChange={(event) => onSortChange(event.target.value)}
          aria-label="Sort order"
          className="rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 px-3 py-2.5 text-sm text-slate-700 dark:text-slate-200 focus:border-brand-500"
        >
          {SORT_OPTIONS.map((option) => (
            <option key={option.value} value={option.value}>{option.label}</option>
          ))}
        </select>
      </div>
    </div>
  );
}

FilterBar.propTypes = {
  onSearch: PropTypes.func.isRequired,
  cropFilter: PropTypes.string.isRequired,
  onCropFilterChange: PropTypes.func.isRequired,
  sortBy: PropTypes.string.isRequired,
  onSortChange: PropTypes.func.isRequired,
};