import { format } from "date-fns";
import { FiClock, FiDownload } from "react-icons/fi";
import PropTypes from "prop-types";

import { Card } from "../common/Card";
import { Button } from "../common/Button";
import { ConfidenceMeter } from "./ConfidenceMeter";
import { TopPredictionsList } from "./TopPredictionsList";

export function PredictionCard({ prediction, onDownloadReport, isDownloading = false }) {
  const isHealthy = prediction.diseaseName?.toLowerCase() === "healthy";

  return (
    <Card className="overflow-hidden !p-0">
      {prediction.isPlaceholderModel && (
        <div className="bg-amber-50 dark:bg-amber-900/20 px-5 py-2.5 text-center text-xs font-medium text-amber-700 dark:text-amber-400">
          ⚠️ The production model hasn&apos;t been deployed yet — this result is from a placeholder model and is not meaningful.
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2">
        <img
          src={prediction.imageUrl}
          alt={`Analyzed crop leaf — ${prediction.diseaseName}`}
          className="h-64 w-full object-cover md:h-full"
        />

        <div className="p-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <span
                className={`inline-block rounded-full px-2.5 py-1 text-xs font-medium ${
                  isHealthy
                    ? "bg-green-50 text-green-700 dark:bg-green-900/30 dark:text-green-400"
                    : "bg-red-50 text-red-700 dark:bg-red-900/30 dark:text-red-400"
                }`}
              >
                {prediction.cropType}
              </span>
              <h2 className="mt-2 text-2xl font-bold text-slate-900 dark:text-white">
                {prediction.diseaseName}
              </h2>
            </div>
            <ConfidenceMeter confidence={prediction.confidence} />
          </div>

          <div className="mt-4 flex items-center gap-1.5 text-xs text-slate-400">
            <FiClock size={13} />
            {prediction.createdAt && format(new Date(prediction.createdAt), "MMM d, yyyy 'at' h:mm a")}
            {typeof prediction.processingTimeMs === "number" && (
              <span>&middot; analyzed in {(prediction.processingTimeMs / 1000).toFixed(1)}s</span>
            )}
          </div>

          {prediction.topPredictions?.length > 1 && (
            <div className="mt-6">
              <h3 className="mb-3 text-sm font-semibold text-slate-700 dark:text-slate-200">
                Top Predictions
              </h3>
              <TopPredictionsList predictions={prediction.topPredictions} />
            </div>
          )}

          {onDownloadReport && (
            <Button
              variant="outline"
              className="mt-6"
              onClick={onDownloadReport}
              isLoading={isDownloading}
              leftIcon={<FiDownload size={16} />}
            >
              Download PDF Report
            </Button>
          )}
        </div>
      </div>
    </Card>
  );
}

PredictionCard.propTypes = {
  prediction: PropTypes.shape({
    predictionId: PropTypes.string,
    imageUrl: PropTypes.string,
    diseaseName: PropTypes.string,
    cropType: PropTypes.string,
    confidence: PropTypes.number,
    topPredictions: PropTypes.array,
    processingTimeMs: PropTypes.number,
    createdAt: PropTypes.string,
    isPlaceholderModel: PropTypes.bool,
  }).isRequired,
  onDownloadReport: PropTypes.func,
  isDownloading: PropTypes.bool,
};