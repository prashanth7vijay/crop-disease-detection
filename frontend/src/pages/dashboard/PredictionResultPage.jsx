import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import toast from "react-hot-toast";
import { FiArrowLeft, FiClock } from "react-icons/fi";

import { ROUTES } from "../../constants/routes";
import { usePrediction } from "../../hooks/usePrediction";
import { getPredictionDetail } from "../../services/historyService";
import { generatePredictionReportPdf } from "../../utils/pdfGenerator";
import { PredictionCard } from "../../components/prediction/PredictionCard";
import { SkeletonCard } from "../../components/common/Skeleton";
import { Button } from "../../components/common/Button";

export default function PredictionResultPage() {
  const { predictionId } = useParams();
  const { latestPrediction } = usePrediction();

  const [prediction, setPrediction] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [isDownloading, setIsDownloading] = useState(false);

  useEffect(() => {
    let isCancelled = false;

    async function loadPrediction() {
      if (latestPrediction?.predictionId === predictionId) {
        setPrediction(latestPrediction);
        setIsLoading(false);
        return;
      }

      setIsLoading(true);
      setLoadError(false);
      try {
        const detail = await getPredictionDetail(predictionId);
        if (!isCancelled) setPrediction(detail);
      } catch {
        if (!isCancelled) setLoadError(true);
      } finally {
        if (!isCancelled) setIsLoading(false);
      }
    }

    loadPrediction();
    return () => {
      isCancelled = true;
    };
  }, [predictionId, latestPrediction]);

  async function handleDownloadReport() {
    if (!prediction) return;
    setIsDownloading(true);
    try {
      await generatePredictionReportPdf(prediction);
    } catch {
      toast.error("Couldn't generate the PDF report. Please try again.");
    } finally {
      setIsDownloading(false);
    }
  }

  if (isLoading) {
    return (
      <div className="mx-auto max-w-3xl">
        <SkeletonCard />
      </div>
    );
  }

  if (loadError || !prediction) {
    return (
      <div className="mx-auto max-w-md py-16 text-center">
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">
          We couldn&apos;t find that prediction
        </h1>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          It may have been deleted, or the link may be incorrect.
        </p>
        <Link to={ROUTES.HISTORY} className="mt-6 inline-block">
          <Button variant="primary">View History</Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-3xl">
      <Link
        to={ROUTES.DASHBOARD}
        className="mb-4 inline-flex items-center gap-1.5 text-sm font-medium text-slate-500 dark:text-slate-400 hover:text-brand-600 dark:hover:text-brand-400"
      >
        <FiArrowLeft size={14} /> Back to Dashboard
      </Link>

      <div className="mb-2 flex items-center gap-2 text-sm text-slate-400">
        <FiClock size={14} /> Diagnosis Result
      </div>

      <PredictionCard
        prediction={prediction}
        onDownloadReport={handleDownloadReport}
        isDownloading={isDownloading}
      />

      <div className="mt-6 flex flex-col gap-3 sm:flex-row">
        <Link to={ROUTES.UPLOAD} className="flex-1">
          <Button variant="primary" fullWidth>Analyze Another Crop</Button>
        </Link>
        <Link to={ROUTES.HISTORY} className="flex-1">
          <Button variant="outline" fullWidth>View Full History</Button>
        </Link>
      </div>
    </div>
  );
}