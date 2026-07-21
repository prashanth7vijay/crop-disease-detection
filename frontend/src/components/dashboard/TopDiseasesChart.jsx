import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import PropTypes from "prop-types";

import { useTheme } from "../../hooks/useTheme";
import { Card } from "../common/Card";
import { EmptyState } from "../common/EmptyState";
import { FiBarChart2 } from "react-icons/fi";

const BAR_COLORS = ["#4f46e5", "#6366f1", "#818cf8", "#a5b4fc", "#c7d2fe"];

export function TopDiseasesChart({ data }) {
  const { theme } = useTheme();
  const isDark = theme === "dark";

  if (!data?.length) {
    return (
      <Card>
        <h2 className="mb-2 font-semibold text-slate-900 dark:text-white">Most Common Diagnoses</h2>
        <EmptyState
          icon={<FiBarChart2 size={20} />}
          title="No data yet"
          description="Analyze a few crops to see your most common diagnoses here."
        />
      </Card>
    );
  }

  return (
    <Card>
      <h2 className="mb-4 font-semibold text-slate-900 dark:text-white">Most Common Diagnoses</h2>
      <div className="h-64 w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ left: 8, right: 16 }}>
            <CartesianGrid
              strokeDasharray="3 3"
              horizontal={false}
              stroke={isDark ? "#2e3138" : "#e2e8f0"}
            />
            <XAxis
              type="number"
              allowDecimals={false}
              tick={{ fill: isDark ? "#94a3b8" : "#64748b", fontSize: 12 }}
            />
            <YAxis
              type="category"
              dataKey="diseaseName"
              width={120}
              tick={{ fill: isDark ? "#94a3b8" : "#64748b", fontSize: 12 }}
            />
            <Tooltip
              contentStyle={{
                background: isDark ? "#1e2028" : "#ffffff",
                border: `1px solid ${isDark ? "#2e3138" : "#e2e8f0"}`,
                borderRadius: "0.75rem",
                fontSize: "0.8rem",
              }}
              cursor={{ fill: isDark ? "rgba(255,255,255,0.04)" : "rgba(15,23,42,0.03)" }}
            />
            <Bar dataKey="count" radius={[0, 6, 6, 0]} barSize={18}>
              {data.map((_, index) => (
                <Cell key={index} fill={BAR_COLORS[index % BAR_COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

TopDiseasesChart.propTypes = {
  data: PropTypes.arrayOf(
    PropTypes.shape({
      diseaseName: PropTypes.string.isRequired,
      count: PropTypes.number.isRequired,
    })
  ),
};