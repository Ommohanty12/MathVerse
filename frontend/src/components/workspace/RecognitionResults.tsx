"use client";

import React, { useEffect, useState } from "react";
import { AlertTriangle, Edit3, RefreshCw } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import type { RecognitionResponse } from "@/lib/types";

interface RecognitionResultsProps {
  result: RecognitionResponse | null;
  activeNumber: number | null;
  isProcessing: boolean;
  errorMessage: string | null;
  onManualCorrect: (corrected: number) => void;
  onRetry: () => void;
  canRetry: boolean;
}

export function RecognitionResults({
  result,
  activeNumber,
  isProcessing,
  errorMessage,
  onManualCorrect,
  onRetry,
  canRetry,
}: RecognitionResultsProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [manualInput, setManualInput] = useState("");
  const [validationError, setValidationError] = useState<string | null>(null);

  useEffect(() => {
    if (activeNumber !== null) {
      setManualInput(String(activeNumber));
    }
    setIsEditing(false);
    setValidationError(null);
  }, [activeNumber, result]);

  const handleSaveManual = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = manualInput.trim();
    if (!/^\d{1,9}$/.test(trimmed)) {
      setValidationError("Enter a valid integer (up to 9 digits).");
      return;
    }
    setValidationError(null);
    setIsEditing(false);
    onManualCorrect(Number.parseInt(trimmed, 10));
  };

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-3">
        <CardTitle>Recognized Number</CardTitle>

        {result?.status === "success" && (
          <Badge variant="success">Recognized</Badge>
        )}
        {result?.status === "error" && (
          <Badge variant="destructive">Error</Badge>
        )}
      </CardHeader>

      <CardContent className="space-y-4">
        {isProcessing && (
          <p className="text-sm text-[#A3A3A3]">Recognizing digits...</p>
        )}

        {errorMessage && !isProcessing && (
          <div className="space-y-2.5 rounded-lg border border-[#F43F5E]/40 bg-[#F43F5E]/10 p-3.5 text-sm text-[#FB7185]">
            <div className="flex items-start gap-2">
              <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-[#F43F5E]" />
              <p className="text-xs leading-relaxed">{errorMessage}</p>
            </div>
            {canRetry && (
              <Button
                type="button"
                size="sm"
                variant="outline"
                onClick={onRetry}
              >
                <RefreshCw className="h-3.5 w-3.5" />
                Retry
              </Button>
            )}
          </div>
        )}

        {!result && !errorMessage && !isProcessing && (
          <p className="text-sm text-[#A3A3A3]">No number recognized yet.</p>
        )}

        {result && result.status === "success" && activeNumber !== null && (
          <>
            <div className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-[#262626] bg-[#0D0D0D] p-4">
              <div>
                <div className="flex items-baseline gap-3">
                  <span className="font-mono text-4xl font-bold tracking-tight text-[#A3E635]">
                    {activeNumber}
                  </span>
                  <span className="text-xs text-[#A3A3A3]">
                    {(result.average_confidence * 100).toFixed(1)}% confidence
                  </span>
                </div>
                {result.recognized_number !== String(activeNumber) && (
                  <p className="mt-1 text-xs text-[#F43F5E]">
                    Corrected from {result.recognized_number}
                  </p>
                )}
              </div>

              <div className="flex items-center gap-2">
                <Button
                  type="button"
                  size="sm"
                  variant="outline"
                  onClick={() => setIsEditing((v) => !v)}
                >
                  <Edit3 className="h-3.5 w-3.5" />
                  {isEditing ? "Cancel" : "Correct"}
                </Button>
                {canRetry && (
                  <Button
                    type="button"
                    size="sm"
                    variant="outline"
                    onClick={onRetry}
                    disabled={isProcessing}
                  >
                    <RefreshCw className="h-3.5 w-3.5" />
                    Retry
                  </Button>
                )}
              </div>
            </div>

            {result.segmentation_warning && (
              <p className="rounded-lg border border-[#F43F5E]/35 bg-[#F43F5E]/10 p-3 text-xs text-[#FB7185]">
                {result.segmentation_warning}
              </p>
            )}

            {isEditing && (
              <form
                onSubmit={handleSaveManual}
                className="space-y-2 rounded-lg border border-[#262626] bg-[#0D0D0D] p-3"
              >
                <div className="flex gap-2">
                  <Input
                    value={manualInput}
                    onChange={(e) => setManualInput(e.target.value)}
                    placeholder="Enter number"
                    className="font-mono"
                  />
                  <Button type="submit" size="sm">
                    Apply
                  </Button>
                </div>
                {validationError && (
                  <p className="text-xs text-[#F43F5E]">{validationError}</p>
                )}
              </form>
            )}

            {result.digits.length > 0 && (
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
                {result.digits.map((d) => {
                  const pct = Math.round(d.confidence * 1000) / 10;
                  return (
                    <div
                      key={`${d.index}-${d.bbox.x}`}
                      className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-3"
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-mono text-xl font-bold text-white">
                          {d.digit}
                        </span>
                        {d.crop_preview_base64 && (
                          /* eslint-disable-next-line @next/next/no-img-element */
                          <img
                            src={d.crop_preview_base64}
                            alt={`Digit ${d.digit}`}
                            className="h-7 w-7 rounded border border-[#262626] bg-black object-contain"
                          />
                        )}
                      </div>
                      <p className="mt-1 mb-1.5 font-mono text-xs text-[#A3A3A3]">
                        {pct.toFixed(1)}%
                      </p>
                      <Progress value={pct} />
                    </div>
                  );
                })}
              </div>
            )}
          </>
        )}
      </CardContent>
    </Card>
  );
}
