import { useEffect, useState } from "react";
import toast from "react-hot-toast";
import { FiClock, FiSearch } from "react-icons/fi";

import { useHistory } from "../../hooks/useHistory";
import { getHistory, searchHistory, deletePrediction } from "../../services/historyService";
import { HistoryCard } from "../../components/history/HistoryCard";
import { FilterBar } from "../../components/history/FilterBar";
import { Pagination } from "../../components/common/Pagination";
import { SkeletonTableRow } from "../../components/common/Skeleton";
import { EmptyState } from "../../components/common/EmptyState";
import { Modal } from "../../components/common/Modal";
import { Button } from "../../components/common/Button";

const PAGE_SIZE = 10;

function sortItems(items, sortBy) {
  const sorted = [...items];
  switch (sortBy) {
    case "oldest":
      return sorted.reverse();
    case "confidence_high":
      return sorted.sort((a, b) => b.confidence - a.confidence);
    case "confidence_low":
      return sorted.sort((a, b) => a.confidence - b.confidence);
    case "newest":
    default:
      return sorted;
  }
}

export default function HistoryPage() {
  const { historyVersion, notifyHistoryChanged } = useHistory();

  const [items, setItems] = useState([]);
  const [pagination, setPagination] = useState({ page: 1, totalPages: 1, totalItems: 0 });
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);

  const [searchTerm, setSearchTerm] = useState("");
  const [cropFilter, setCropFilter] = useState("");
  const [sortBy, setSortBy] = useState("newest");
  const [page, setPage] = useState(1);

  const [pendingDeleteItem, setPendingDeleteItem] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);

  useEffect(() => {
    let isCancelled = false;

    async function loadHistory() {
      setIsLoading(true);
      setLoadError(false);
      try {
        const result = cropFilter
          ? await searchHistory({ cropType: cropFilter, page, limit: PAGE_SIZE })
          : await getHistory({ page, limit: PAGE_SIZE });

        if (!isCancelled) {
          setItems(result.items);
          setPagination(result.pagination);
        }
      } catch {
        if (!isCancelled) setLoadError(true);
      } finally {
        if (!isCancelled) setIsLoading(false);
      }
    }

    loadHistory();
    return () => {
      isCancelled = true;
    };
  }, [page, cropFilter, historyVersion]);

  useEffect(() => {
    setPage(1);
  }, [cropFilter]);

  const visibleItems = sortItems(
    items.filter((item) =>
      item.diseaseName?.toLowerCase().includes(searchTerm.toLowerCase())
    ),
    sortBy
  );

  async function handleConfirmDelete() {
    if (!pendingDeleteItem) return;
    setIsDeleting(true);
    try {
      await deletePrediction(pendingDeleteItem.predictionId);
      toast.success("Prediction deleted.");
      notifyHistoryChanged();
      setPendingDeleteItem(null);
      setPage((current) => current);
      setItems((prev) => prev.filter((item) => item.predictionId !== pendingDeleteItem.predictionId));
    } catch {
      toast.error("Couldn't delete this prediction. Please try again.");
    } finally {
      setIsDeleting(false);
    }
  }

  return (
    <div className="mx-auto max-w-4xl">
      <div className="mb-6 flex items-center gap-2">
        <FiClock className="text-brand-600 dark:text-brand-400" size={22} />
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Prediction History</h1>
      </div>

      <FilterBar
        onSearch={setSearchTerm}
        cropFilter={cropFilter}
        onCropFilterChange={setCropFilter}
        sortBy={sortBy}
        onSortChange={setSortBy}
      />

      <div className="mt-5 space-y-3">
        {isLoading &&
          Array.from({ length: 5 }).map((_, index) => <SkeletonTableRow key={index} />)}

        {!isLoading && loadError && (
          <EmptyState
            icon={<FiSearch size={22} />}
            title="Couldn't load your history"
            description="Something went wrong while fetching your predictions. Please try refreshing the page."
          />
        )}

        {!isLoading && !loadError && visibleItems.length === 0 && (
          <EmptyState
            icon={<FiSearch size={22} />}
            title={searchTerm || cropFilter ? "No matching predictions" : "No predictions yet"}
            description={
              searchTerm || cropFilter
                ? "Try adjusting your search or filter."
                : "Upload your first crop photo to see it show up here."
            }
          />
        )}

        {!isLoading &&
          !loadError &&
          visibleItems.map((item) => (
            <HistoryCard key={item.predictionId} item={item} onDeleteClick={setPendingDeleteItem} />
          ))}
      </div>

      {!isLoading && !loadError && pagination.totalPages > 1 && (
        <div className="mt-6">
          <Pagination
            currentPage={pagination.page}
            totalPages={pagination.totalPages}
            onPageChange={setPage}
          />
        </div>
      )}

      <Modal
        isOpen={Boolean(pendingDeleteItem)}
        onClose={() => setPendingDeleteItem(null)}
        title="Delete this prediction?"
      >
        <p className="text-sm text-slate-500 dark:text-slate-400">
          This will permanently delete the prediction for{" "}
          <strong>{pendingDeleteItem?.diseaseName}</strong> and its image. This
          action cannot be undone.
        </p>
        <div className="mt-5 flex justify-end gap-3">
          <Button variant="secondary" onClick={() => setPendingDeleteItem(null)}>
            Cancel
          </Button>
          <Button variant="danger" onClick={handleConfirmDelete} isLoading={isDeleting}>
            Delete
          </Button>
        </div>
      </Modal>
    </div>
  );
}