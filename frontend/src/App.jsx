import { BrowserRouter } from "react-router-dom";

import { ThemeProvider } from "./context/ThemeContext";
import { AuthProvider } from "./context/AuthContext";
import { PredictionProvider } from "./context/PredictionContext";
import { HistoryProvider } from "./context/HistoryContext";
import { AppRoutes } from "./router/AppRoutes";
import { ErrorBoundary } from "./components/common/ErrorBoundary";
import { Toaster } from "./components/common/Toaster";

function App() {
  return (
    <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <PredictionProvider>
            <HistoryProvider>
              <BrowserRouter>
                <Toaster />
                <AppRoutes />
              </BrowserRouter>
            </HistoryProvider>
          </PredictionProvider>
        </AuthProvider>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

export default App;