import { createContext, useMemo, useState } from "react";
import PropTypes from "prop-types";

export const PredictionContext = createContext(undefined);

/**
 * @param {{ children: React.ReactNode }} props
 */
export function PredictionProvider({ children }) {
  const [latestPrediction, setLatestPrediction] = useState(null);

  const value = useMemo(
    () => ({ latestPrediction, setLatestPrediction }),
    [latestPrediction]
  );

  return <PredictionContext.Provider value={value}>{children}</PredictionContext.Provider>;
}

PredictionProvider.propTypes = {
  children: PropTypes.node.isRequired,
};