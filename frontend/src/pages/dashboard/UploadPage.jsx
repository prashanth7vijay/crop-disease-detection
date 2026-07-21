import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { FiZap } from "react-icons/fi";

import { ROUTES } from "../../constants/routes";
import { useAuth } from "../../hooks/useAuth";
import { usePrediction } from "../../hooks/usePrediction";
import { compressImage } from "../../utils/imageCompression";
import { uploadImageToCloudinary } from "../../services/cloudinaryService";
import { predictDisease } from "../../services/predictionService";
import { FileUploader } from "../../components/upload/FileUploader";
import { UploadProgressBar } from "../../components/upload/UploadProgressBar";
import { Button } from "../../components/common/Button";
import { Card } from "../../components/common/Card";

const STAGE_LABELS = {
  compressing: "Compressing image...",
  uploading: "Uploading to secure storage...",
  analyzing: "Running AI analysis...",
};

export default function UploadPage() {
  const { currentUser } = useAuth();
  const { setLatestPrediction } = usePrediction();
  const navigate = useNavigate();

  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [stage, setStage] = useState("idle"); // idle | compressing | uploading | analyzing
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState("");

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  function handleFileSelected(file) {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
    setError("");
  }

  function handleRemove() {
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    setSelectedFile(null);
    setPreviewUrl(null);
    setError("");
  }

  async function handleAnalyze() {
    if (!selectedFile || !currentUser) return;

    setError("");
    try {
      setStage("compressing");
      setProgress(0);
      const compressedFile = await compressImage(selectedFile);

      setStage("uploading");
      const { publicId, imageUrl } = await uploadImageToCloudinary(
        compressedFile,
        currentUser.uid,
        (percent) => setProgress(percent)
      );

      setStage("analyzing");
      setProgress(100);
      const result = await predictDisease({
        imageStoragePath: publicId,
        imageUrl,
      });

      setLatestPrediction(result);
      toast.success("Analysis complete!");
      navigate(ROUTES.predictionResult(result.predictionId));
    } catch (error) {
    console.error("FULL ANALYZE ERROR:", error);
    console.error(error?.stack);
    toast.error("Something went wrong during analysis. Please try again.");
    }
  }

  const isProcessing = stage !== "idle";

  return (
    <div className="mx-auto max-w-2xl">
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white">Analyze a Crop</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
          Upload a clear photo of the affected leaf to get an instant diagnosis.
        </p>
      </div>

      <Card>
        <FileUploader
          selectedFile={selectedFile}
          previewUrl={previewUrl}
          onFileSelected={handleFileSelected}
          onRemove={handleRemove}
          onError={setError}
          disabled={isProcessing}
        />

        {error && (
          <p role="alert" className="mt-4 rounded-lg bg-red-50 dark:bg-red-900/20 px-3 py-2 text-sm text-red-600 dark:text-red-400">
            {error}
          </p>
        )}

        {isProcessing && (
          <div className="mt-5">
            <UploadProgressBar percent={progress} label={STAGE_LABELS[stage]} />
          </div>
        )}

        <Button
          variant="primary"
          fullWidth
          size="lg"
          className="mt-6"
          disabled={!selectedFile}
          isLoading={isProcessing}
          onClick={handleAnalyze}
          leftIcon={!isProcessing && <FiZap size={18} />}
        >
          {isProcessing ? STAGE_LABELS[stage] : "Analyze Image"}
        </Button>
      </Card>
    </div>
  );
}