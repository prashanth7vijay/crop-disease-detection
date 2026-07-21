import { useCallback, useRef } from "react";
import { useDropzone } from "react-dropzone";
import { motion } from "framer-motion";
import { FiCamera, FiImage, FiUploadCloud, FiX } from "react-icons/fi";
import PropTypes from "prop-types";

import { ALLOWED_IMAGE_TYPES, MAX_UPLOAD_SIZE_BYTES } from "../../constants/config";
import { validateImageFile } from "../../utils/validators";

export function FileUploader({
  selectedFile,
  previewUrl,
  onFileSelected,
  onRemove,
  onError,
  disabled = false,
}) {
  const cameraInputRef = useRef(null);

  const handleFiles = useCallback(
    (files) => {
      const file = files[0];
      if (!file) return;

      const validationError = validateImageFile(file);
      if (validationError) {
        onError(validationError);
        return;
      }
      onFileSelected(file);
    },
    [onFileSelected, onError]
  );

  const onDrop = useCallback(
    (acceptedFiles, rejectedFiles) => {
      if (rejectedFiles.length > 0) {
        onError("That file couldn't be accepted. Please upload a JPG or PNG image.");
        return;
      }
      handleFiles(acceptedFiles);
    },
    [handleFiles, onError]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "image/jpeg": [], "image/png": [] },
    maxSize: MAX_UPLOAD_SIZE_BYTES,
    multiple: false,
    disabled: disabled || Boolean(selectedFile),
  });

  function handleCameraChange(event) {
    handleFiles(Array.from(event.target.files || []));
    event.target.value = "";
  }

  if (selectedFile && previewUrl) {
    return (
      <motion.div
        initial={{ opacity: 0, scale: 0.98 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.25 }}
        className="relative overflow-hidden rounded-2xl border border-slate-200 dark:border-slate-800"
      >
        <img
          src={previewUrl}
          alt="Selected crop leaf preview"
          className="h-72 w-full object-cover sm:h-96"
        />
        <button
          type="button"
          onClick={onRemove}
          disabled={disabled}
          aria-label="Remove selected image"
          className="absolute right-3 top-3 flex h-9 w-9 items-center justify-center rounded-full bg-slate-900/70 text-white hover:bg-slate-900/90 disabled:opacity-50"
        >
          <FiX size={18} />
        </button>
        <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-slate-900/70 to-transparent px-4 py-3">
          <p className="truncate text-sm font-medium text-white">{selectedFile.name}</p>
          <p className="text-xs text-white/70">
            {(selectedFile.size / (1024 * 1024)).toFixed(2)} MB
          </p>
        </div>
      </motion.div>
    );
  }

  return (
    <div className="space-y-3">
      <div
        {...getRootProps()}
        className={`flex cursor-pointer flex-col items-center justify-center gap-3 rounded-2xl border-2 border-dashed px-6 py-14 text-center transition-colors ${
          isDragActive
            ? "border-brand-500 bg-brand-50 dark:bg-brand-900/20"
            : "border-slate-300 dark:border-slate-700 hover:border-brand-400 dark:hover:border-brand-600"
        }`}
      >
        <input {...getInputProps()} aria-label="Upload crop image" />
        <div className="flex h-14 w-14 items-center justify-center rounded-full bg-brand-50 dark:bg-brand-900/30 text-brand-600 dark:text-brand-400">
          <FiUploadCloud size={26} />
        </div>
        <div>
          <p className="font-medium text-slate-700 dark:text-slate-200">
            {isDragActive ? "Drop the image here" : "Drag & drop a leaf photo, or click to browse"}
          </p>
          <p className="mt-1 text-sm text-slate-400">
            JPG or PNG, up to {(MAX_UPLOAD_SIZE_BYTES / (1024 * 1024)).toFixed(0)}MB
          </p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
        <span className="text-xs font-medium text-slate-400">OR</span>
        <div className="h-px flex-1 bg-slate-200 dark:bg-slate-800" />
      </div>

      <button
        type="button"
        onClick={() => cameraInputRef.current?.click()}
        disabled={disabled}
        className="flex w-full items-center justify-center gap-2 rounded-xl border border-slate-300 dark:border-slate-700 py-3 text-sm font-medium text-slate-600 dark:text-slate-300 hover:bg-slate-50 dark:hover:bg-slate-800 disabled:opacity-50"
      >
        <FiCamera size={18} />
        Take a Photo
      </button>
      <input
        ref={cameraInputRef}
        type="file"
        accept={ALLOWED_IMAGE_TYPES.join(",")}
        capture="environment"
        onChange={handleCameraChange}
        className="hidden"
        aria-hidden="true"
      />

      <p className="flex items-center justify-center gap-1.5 text-xs text-slate-400">
        <FiImage size={13} /> Clear, well-lit photos of a single leaf work best
      </p>
    </div>
  );
}

FileUploader.propTypes = {
  selectedFile: PropTypes.instanceOf(File),
  previewUrl: PropTypes.string,
  onFileSelected: PropTypes.func.isRequired,
  onRemove: PropTypes.func.isRequired,
  onError: PropTypes.func.isRequired,
  disabled: PropTypes.bool,
};