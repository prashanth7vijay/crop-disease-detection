import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { FiActivity, FiCalendar, FiTrendingUp, FiUploadCloud } from "react-icons/fi";
import { format } from "date-fns";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import { useHistory } from "../../hooks/useHistory";
import { getDashboardStats } from "../../services/dashboardService";
import { StatCard } from "../../components/dashboard/StatCard";
import { TopDiseasesChart } from "../../components/dashboard/TopDiseasesChart";
import { HistoryCard } from "../../components/history/HistoryCard";
import { SkeletonCard, SkeletonTableRow } from "../../components/common/Skeleton";
import { EmptyState } from "../../components/common/EmptyState";
import { Button } from "../../components/common/Button";

export default function DashboardPage() {
  const { currentUser } = useAuth();
  const { historyVersion } = useHistory();

  const [stats, setStats] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let isCancelled = false;

    async function loadStats() {
      setIsLoading(true);
      try {
        const result = await getDashboardStats();
        if (!isCancelled) setStats(result);
      } catch {
      } finally {
        if (!isCancelled) setIsLoading(false);
      }
    }

    loadStats();
    return () => {
      isCancelled = true;
    };
  }, [historyVersion]);

  const firstName = currentUser?.displayName?.split(" ")[0] || "there";

  return (
    <div className="mx-auto max-w-5xl">
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-white">
            Welcome back, {firstName} 👋
          </h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
            Here&apos;s an overview of your crop diagnostics.
          </p>
        </div>
        <Link to={ROUTES.UPLOAD}>
          <Button variant="primary" leftIcon={<FiUploadCloud size={18} />}>
            Analyze a Crop
          </Button>
        </Link>
      </div>

      {isLoading ? (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
          <SkeletonCard />
          <SkeletonCard />
          <SkeletonCard />
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-5 sm:grid-cols-3">
          <StatCard
            icon={<FiActivity size={20} />}
            label="Total Predictions"
            value={stats?.totalPredictions ?? 0}
          />
          <StatCard
            icon={<FiTrendingUp size={20} />}
            label="Most Common Diagnosis"
            value={stats?.topDiseases?.[0]?.diseaseName ?? "—"}
            accentClassName="bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400"
          />
          <StatCard
            icon={<FiCalendar size={20} />}
            label="Member Since"
            value={stats?.memberSince ? format(new Date(stats.memberSince), "MMM yyyy") : "—"}
            accentClassName="bg-green-50 dark:bg-green-900/30 text-green-600 dark:text-green-400"
          />
        </div>
      )}

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-5">
        <div className="lg:col-span-2">
          {isLoading ? <SkeletonCard /> : <TopDiseasesChart data={stats?.topDiseases} />}
        </div>

        <div className="lg:col-span-3">
          <h2 className="mb-3 font-semibold text-slate-900 dark:text-white">Recent Predictions</h2>
          <div className="space-y-3">
            {isLoading &&
              Array.from({ length: 3 }).map((_, index) => <SkeletonTableRow key={index} />)}

            {!isLoading && (!stats?.recentPredictions || stats.recentPredictions.length === 0) && (
              <EmptyState
                icon={<FiUploadCloud size={20} />}
                title="No predictions yet"
                description="Upload your first crop photo to get started."
                action={
                  <Link to={ROUTES.UPLOAD}>
                    <Button variant="primary" size="sm">Analyze a Crop</Button>
                  </Link>
                }
              />
            )}

            {!isLoading &&
              stats?.recentPredictions?.map((item) => (
                <HistoryCard key={item.predictionId} item={item} />
              ))}
          </div>

          {!isLoading && stats?.recentPredictions?.length > 0 && (
            <Link
              to={ROUTES.HISTORY}
              className="mt-3 inline-block text-sm font-medium text-brand-600 dark:text-brand-400 hover:underline"
            >
              View full history &rarr;
            </Link>
          )}
        </div>
      </div>
    </div>
  );
}