"use client";

import React, { useRef, useState } from "react";
import { Loader2, UploadCloud, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface ImageUploaderProps {
  onRecognize: (file: File) => Promise<void>;
  isProcessing: boolean;
}

export function ImageUploader({
  onRecognize,
  isProcessing,
}: ImageUploaderProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [fileError, setFileError] = useState<string | null>(null);

  const handleFileSelection = (file: File | undefined) => {
    if (!file) return;
    setFileError(null);

    if (!file.type.startsWith("image/")) {
      setFileError("Select a PNG, JPG, WEBP, or BMP image.");
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      setFileError("Image must be smaller than 10 MB.");
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    setSelectedFile(file);
    setPreviewUrl(URL.createObjectURL(file));
  };

  const clearSelection = () => {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setSelectedFile(null);
    setPreviewUrl(null);
    setFileError(null);
    if (inputRef.current) {
      inputRef.current.value = "";
    }
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    if (isProcessing) return;
    const file = e.dataTransfer.files?.[0];
    handleFileSelection(file);
  };

  const handleRecognizeClick = async () => {
    if (!selectedFile || isProcessing) return;
    await onRecognize(selectedFile);
  };

  return (
    <div className="space-y-3">
      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg,image/webp,image/bmp"
        className="hidden"
        onChange={(e) => handleFileSelection(e.target.files?.[0])}
      />

      {!previewUrl ? (
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => inputRef.current?.click()}
          role="button"
          tabIndex={0}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              inputRef.current?.click();
            }
          }}
          className={cn(
            "flex min-h-[210px] cursor-pointer flex-col items-center justify-center rounded-xl border border-dashed p-6 text-center transition-colors",
            isDragging
              ? "border-[#A3E635] bg-[#A3E635]/5"
              : "border-[#262626] bg-[#0D0D0D] hover:border-[#404040]"
          )}
        >
          <UploadCloud className="mb-2 h-6 w-6 text-[#A3E635]" />
          <p className="text-sm font-medium text-white">
            Drop an image or click to upload
          </p>
        </div>
      ) : (
        <div className="space-y-2.5 rounded-xl border border-[#262626] bg-[#0D0D0D] p-3.5">
          <div className="flex items-center justify-between">
            <span className="max-w-[240px] truncate text-xs font-medium text-[#A3A3A3]">
              {selectedFile?.name}
            </span>
            <Button
              type="button"
              size="sm"
              variant="ghost"
              onClick={clearSelection}
              disabled={isProcessing}
            >
              <X className="h-4 w-4" />
              Remove
            </Button>
          </div>

          <div className="flex max-h-[210px] items-center justify-center overflow-hidden rounded-lg border border-[#262626] bg-[#171717] p-3">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              src={previewUrl}
              alt="Uploaded handwritten number preview"
              className="max-h-[185px] w-auto object-contain"
            />
          </div>
        </div>
      )}

      {fileError && (
        <p className="rounded-lg border border-[#F43F5E]/40 bg-[#F43F5E]/10 px-3 py-2 text-xs text-[#F43F5E]">
          {fileError}
        </p>
      )}

      <div className="flex justify-end">
        <Button
          type="button"
          size="lg"
          onClick={handleRecognizeClick}
          disabled={!selectedFile || isProcessing}
          className="w-full sm:w-auto"
        >
          {isProcessing ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Recognizing...
            </>
          ) : (
            "Recognize Image"
          )}
        </Button>
      </div>
    </div>
  );
}
