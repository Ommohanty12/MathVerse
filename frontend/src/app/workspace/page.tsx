"use client";

import React, { useCallback, useRef, useState } from "react";
import { PenTool, UploadCloud } from "lucide-react";
import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { DrawingCanvas } from "@/components/workspace/DrawingCanvas";
import { ImageUploader } from "@/components/workspace/ImageUploader";
import { RecognitionResults } from "@/components/workspace/RecognitionResults";
import { NumberAnalysisPanel } from "@/components/workspace/NumberAnalysisPanel";
import { AiTutorChat } from "@/components/workspace/AiTutorChat";
import {
  analyzeNumber,
  recognizeCanvasImage,
  recognizeUploadedImage,
  sendTutorMessage,
} from "@/lib/api";
import type {
  MathAnalysisResponse,
  RecognitionResponse,
  TutorMessage,
} from "@/lib/types";

type LastInputRef =
  | { type: "canvas"; dataUrl: string }
  | { type: "upload"; file: File }
  | null;

export default function WorkspacePage() {
  const [recognitionResult, setRecognitionResult] =
    useState<RecognitionResponse | null>(null);
  const [activeNumber, setActiveNumber] = useState<number | null>(null);
  const [mathAnalysis, setMathAnalysis] =
    useState<MathAnalysisResponse | null>(null);
  const [messages, setMessages] = useState<TutorMessage[]>([]);

  const [isRecognizing, setIsRecognizing] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isSendingChat, setIsSendingChat] = useState(false);
  const [recognitionError, setRecognitionError] = useState<string | null>(null);

  const lastInputRef = useRef<LastInputRef>(null);

  const runMathAnalysis = useCallback(async (num: number) => {
    setIsAnalyzing(true);
    try {
      const analysis = await analyzeNumber(num);
      setMathAnalysis(analysis);
    } catch (err) {
      console.error("Math analysis error:", err);
      setMathAnalysis(null);
    } finally {
      setIsAnalyzing(false);
    }
  }, []);

  const handleRecognitionOutcome = useCallback(
    async (res: RecognitionResponse) => {
      setRecognitionResult(res);
      if (res.status === "success" && res.numeric_value !== null) {
        setRecognitionError(null);
        setActiveNumber(res.numeric_value);
        setMessages([]);
        await runMathAnalysis(res.numeric_value);
      } else {
        setRecognitionError(
          res.message || "Could not recognize digits in the provided input."
        );
      }
    },
    [runMathAnalysis]
  );

  const handleCanvasRecognize = async (dataUrl: string) => {
    lastInputRef.current = { type: "canvas", dataUrl };
    setIsRecognizing(true);
    setRecognitionError(null);
    try {
      const res = await recognizeCanvasImage(dataUrl);
      await handleRecognitionOutcome(res);
    } catch (err) {
      setRecognitionError(
        err instanceof Error
          ? err.message
          : "Failed to communicate with recognition backend."
      );
    } finally {
      setIsRecognizing(false);
    }
  };

  const handleUploadRecognize = async (file: File) => {
    lastInputRef.current = { type: "upload", file };
    setIsRecognizing(true);
    setRecognitionError(null);
    try {
      const res = await recognizeUploadedImage(file);
      await handleRecognitionOutcome(res);
    } catch (err) {
      setRecognitionError(
        err instanceof Error
          ? err.message
          : "Failed to communicate with recognition backend."
      );
    } finally {
      setIsRecognizing(false);
    }
  };

  const handleRetry = async () => {
    const last = lastInputRef.current;
    if (!last) return;
    if (last.type === "canvas") {
      await handleCanvasRecognize(last.dataUrl);
    } else {
      await handleUploadRecognize(last.file);
    }
  };

  const handleManualCorrect = async (corrected: number) => {
    setActiveNumber(corrected);
    setMessages([]);
    await runMathAnalysis(corrected);
  };

  const handleSendTutorMessage = async (text: string) => {
    if (activeNumber === null) return;

    const userMsg: TutorMessage = {
      id: `${Date.now()}-user`,
      role: "user",
      content: text,
      timestamp: new Date().toISOString(),
    };

    const historyPayload = messages.map((m) => ({
      role: m.role,
      content: m.content,
    }));

    setMessages((prev) => [...prev, userMsg]);
    setIsSendingChat(true);

    try {
      const response = await sendTutorMessage({
        recognized_number: activeNumber,
        message: text,
        history: historyPayload,
      });

      const assistantMsg: TutorMessage = {
        id: `${Date.now()}-assistant`,
        role: "assistant",
        content: response.reply,
        operation_detected: response.operation_detected,
        verified_calculation: response.verified_calculation,
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      const errorMsg: TutorMessage = {
        id: `${Date.now()}-err`,
        role: "assistant",
        content:
          err instanceof Error
            ? `Sorry, I encountered an issue: ${err.message}`
            : "Sorry, I could not reach the tutor service.",
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsSendingChat(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col bg-[#0D0D0D]">
      <Navbar />

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6">
        <div className="grid items-start gap-5 lg:grid-cols-12">
          {/* Left Column: Input + Recognition + Number Breakdown */}
          <div className="space-y-5 lg:col-span-7">
            <Card>
              <CardHeader className="pb-3">
                <CardTitle>Draw or Upload</CardTitle>
              </CardHeader>
              <CardContent>
                <Tabs defaultValue="canvas" className="w-full">
                  <TabsList className="grid w-full grid-cols-2">
                    <TabsTrigger value="canvas">
                      <PenTool className="h-4 w-4" />
                      Draw
                    </TabsTrigger>
                    <TabsTrigger value="upload">
                      <UploadCloud className="h-4 w-4" />
                      Upload
                    </TabsTrigger>
                  </TabsList>

                  <TabsContent value="canvas">
                    <DrawingCanvas
                      onRecognize={handleCanvasRecognize}
                      isProcessing={isRecognizing}
                    />
                  </TabsContent>

                  <TabsContent value="upload">
                    <ImageUploader
                      onRecognize={handleUploadRecognize}
                      isProcessing={isRecognizing}
                    />
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>

            <RecognitionResults
              result={recognitionResult}
              activeNumber={activeNumber}
              isProcessing={isRecognizing}
              errorMessage={recognitionError}
              onManualCorrect={handleManualCorrect}
              onRetry={handleRetry}
              canRetry={lastInputRef.current !== null}
            />

            <NumberAnalysisPanel
              analysis={mathAnalysis}
              isLoading={isAnalyzing}
            />
          </div>

          {/* Right Column: Conversational AI Tutor */}
          <div className="lg:col-span-5 lg:sticky lg:top-20">
            <AiTutorChat
              activeNumber={activeNumber}
              messages={messages}
              isSending={isSendingChat}
              onSendMessage={handleSendTutorMessage}
              onClearConversation={() => setMessages([])}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
