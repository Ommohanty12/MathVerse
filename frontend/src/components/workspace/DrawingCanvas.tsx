"use client";

import React, { useCallback, useEffect, useRef, useState } from "react";
import { Eraser, Loader2, Pen, Trash2, Undo2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface DrawingCanvasProps {
  onRecognize: (dataUrl: string) => Promise<void>;
  isProcessing: boolean;
}

const CANVAS_WIDTH = 720;
const CANVAS_HEIGHT = 280;
const BG_COLOR = "#0D0D0D";
const INK_COLOR = "#FFFFFF";

export function DrawingCanvas({
  onRecognize,
  isProcessing,
}: DrawingCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const historyRef = useRef<ImageData[]>([]);
  const isDrawingRef = useRef(false);
  const lastPointRef = useRef<{ x: number; y: number } | null>(null);

  const [tool, setTool] = useState<"pen" | "eraser">("pen");
  const [strokeWidth, setStrokeWidth] = useState<number>(14);
  const [hasInk, setHasInk] = useState<boolean>(false);
  const [canUndo, setCanUndo] = useState<boolean>(false);

  const initCanvas = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (!ctx) return;

    ctx.fillStyle = BG_COLOR;
    ctx.fillRect(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
    historyRef.current = [ctx.getImageData(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT)];
    setCanUndo(false);
    setHasInk(false);
  }, []);

  useEffect(() => {
    initCanvas();
  }, [initCanvas]);

  const checkHasInk = (ctx: CanvasRenderingContext2D) => {
    const img = ctx.getImageData(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT).data;
    for (let i = 0; i < img.length; i += 16) {
      if (img[i] > 28 || img[i + 1] > 28 || img[i + 2] > 28) {
        return true;
      }
    }
    return false;
  };

  const getCoordinates = (e: React.PointerEvent<HTMLCanvasElement>) => {
    const canvas = canvasRef.current;
    if (!canvas) return { x: 0, y: 0 };
    const rect = canvas.getBoundingClientRect();
    const scaleX = CANVAS_WIDTH / rect.width;
    const scaleY = CANVAS_HEIGHT / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  };

  const handlePointerDown = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (isProcessing) return;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d", { willReadFrequently: true });
    if (!canvas || !ctx) return;

    canvas.setPointerCapture(e.pointerId);
    isDrawingRef.current = true;
    const pt = getCoordinates(e);
    lastPointRef.current = pt;

    ctx.beginPath();
    ctx.arc(
      pt.x,
      pt.y,
      (tool === "eraser" ? strokeWidth * 1.8 : strokeWidth) / 2,
      0,
      Math.PI * 2
    );
    ctx.fillStyle = tool === "eraser" ? BG_COLOR : INK_COLOR;
    ctx.fill();
  };

  const handlePointerMove = (e: React.PointerEvent<HTMLCanvasElement>) => {
    if (!isDrawingRef.current || isProcessing) return;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d", { willReadFrequently: true });
    if (!canvas || !ctx || !lastPointRef.current) return;

    const pt = getCoordinates(e);
    ctx.beginPath();
    ctx.moveTo(lastPointRef.current.x, lastPointRef.current.y);
    ctx.lineTo(pt.x, pt.y);
    ctx.strokeStyle = tool === "eraser" ? BG_COLOR : INK_COLOR;
    ctx.lineWidth = tool === "eraser" ? strokeWidth * 1.8 : strokeWidth;
    ctx.lineCap = "round";
    ctx.lineJoin = "round";
    ctx.stroke();

    lastPointRef.current = pt;
  };

  const finishStroke = () => {
    if (!isDrawingRef.current) return;
    isDrawingRef.current = false;
    lastPointRef.current = null;

    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d", { willReadFrequently: true });
    if (!canvas || !ctx) return;

    const snapshot = ctx.getImageData(0, 0, CANVAS_WIDTH, CANVAS_HEIGHT);
    const nextHistory = [...historyRef.current, snapshot].slice(-26);
    historyRef.current = nextHistory;
    setCanUndo(nextHistory.length > 1);
    setHasInk(checkHasInk(ctx));
  };

  const handleUndo = () => {
    if (historyRef.current.length <= 1 || isProcessing) return;
    const canvas = canvasRef.current;
    const ctx = canvas?.getContext("2d", { willReadFrequently: true });
    if (!canvas || !ctx) return;

    historyRef.current = historyRef.current.slice(0, -1);
    const prev = historyRef.current[historyRef.current.length - 1];
    ctx.putImageData(prev, 0, 0);
    setCanUndo(historyRef.current.length > 1);
    setHasInk(checkHasInk(ctx));
  };

  const handleClear = () => {
    if (isProcessing) return;
    initCanvas();
  };

  const handleRecognizeClick = async () => {
    const canvas = canvasRef.current;
    if (!canvas || !hasInk || isProcessing) return;
    const dataUrl = canvas.toDataURL("image/png");
    await onRecognize(dataUrl);
  };

  return (
    <div className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-1.5">
          <Button
            type="button"
            size="sm"
            variant={tool === "pen" ? "default" : "outline"}
            onClick={() => setTool("pen")}
            disabled={isProcessing}
          >
            <Pen className="h-3.5 w-3.5" />
            Pen
          </Button>
          <Button
            type="button"
            size="sm"
            variant={tool === "eraser" ? "default" : "outline"}
            onClick={() => setTool("eraser")}
            disabled={isProcessing}
          >
            <Eraser className="h-3.5 w-3.5" />
            Eraser
          </Button>

          <div className="flex items-center gap-1 rounded-md border border-[#262626] bg-[#0D0D0D] px-1.5 py-1">
            {[10, 14, 18].map((sz) => (
              <button
                key={sz}
                type="button"
                onClick={() => setStrokeWidth(sz)}
                aria-label={`Brush size ${sz}`}
                className={cn(
                  "flex h-6 w-6 items-center justify-center rounded transition-colors",
                  strokeWidth === sz
                    ? "bg-[#262626] ring-1 ring-[#A3E635]"
                    : "hover:bg-[#1E1E1E]"
                )}
              >
                <span
                  className="rounded-full bg-white"
                  style={{
                    width: sz === 10 ? 5 : sz === 14 ? 8 : 11,
                    height: sz === 10 ? 5 : sz === 14 ? 8 : 11,
                  }}
                />
              </button>
            ))}
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={handleUndo}
            disabled={!canUndo || isProcessing}
          >
            <Undo2 className="h-3.5 w-3.5" />
            Undo
          </Button>
          <Button
            type="button"
            size="sm"
            variant="outline"
            onClick={handleClear}
            disabled={!hasInk || isProcessing}
          >
            <Trash2 className="h-3.5 w-3.5" />
            Clear
          </Button>
        </div>
      </div>

      <div className="relative overflow-hidden rounded-xl border border-[#262626] bg-[#0D0D0D]">
        {!hasInk && (
          <div className="pointer-events-none absolute inset-0 flex items-center justify-center">
            <p className="text-sm text-[#525252]">Draw a number</p>
          </div>
        )}
        <canvas
          ref={canvasRef}
          width={CANVAS_WIDTH}
          height={CANVAS_HEIGHT}
          onPointerDown={handlePointerDown}
          onPointerMove={handlePointerMove}
          onPointerUp={finishStroke}
          onPointerCancel={finishStroke}
          className={cn(
            "relative z-10 block w-full touch-none select-none bg-transparent aspect-[720/280]",
            tool === "eraser" ? "cursor-cell" : "cursor-crosshair"
          )}
        />
      </div>

      <div className="flex justify-end">
        <Button
          type="button"
          size="lg"
          onClick={handleRecognizeClick}
          disabled={!hasInk || isProcessing}
          className="w-full sm:w-auto"
        >
          {isProcessing ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              Recognizing...
            </>
          ) : (
            "Recognize Number"
          )}
        </Button>
      </div>
    </div>
  );
}
