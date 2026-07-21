import { createContext, useCallback, useMemo, useState } from "react";
import PropTypes from "prop-types";

export const HistoryContext = createContext(undefined);

/**
 * @param {{ children: React.ReactNode }} props
 */
export function HistoryProvider({ children }) {
  const [historyVersion, setHistoryVersion] = useState(0);

  const notifyHistoryChanged = useCallback(() => {
    setHistoryVersion((prev) => prev + 1);
  }, []);

  const value = useMemo(
    () => ({ historyVersion, notifyHistoryChanged }),
    [historyVersion, notifyHistoryChanged]
  );

  return <HistoryContext.Provider value={value}>{children}</HistoryContext.Provider>;
}

HistoryProvider.propTypes = {
  children: PropTypes.node.isRequired,
};