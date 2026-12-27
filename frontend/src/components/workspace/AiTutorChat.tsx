"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import { Eraser, Loader2, Send } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import type { TutorMessage } from "@/lib/types";
import { cn } from "@/lib/utils";

interface AiTutorChatProps {
  activeNumber: number | null;
  messages: TutorMessage[];
  isSending: boolean;
  onSendMessage: (message: string) => Promise<void>;
  onClearConversation: () => void;
}

export function AiTutorChat({
  activeNumber,
  messages,
  isSending,
  onSendMessage,
  onClearConversation,
}: AiTutorChatProps) {
  const [inputValue, setInputValue] = useState("");
  const scrollEndRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    scrollEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isSending]);

  const suggestedQuestions = useMemo(() => {
    if (activeNumber === null) return [];
    const firstDigit = String(activeNumber)[0];
    return [
      "What if I add 3?",
      "Multiply it by 5",
      `Place value of ${firstDigit}?`,
      "Explain this number",
      "Is it divisible by 3?",
      "Give me a similar question",
    ];
  }, [activeNumber]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = inputValue.trim();
    if (!trimmed || activeNumber === null || isSending) return;
    setInputValue("");
    await onSendMessage(trimmed);
  };

  const handleSuggestion = async (q: string) => {
    if (activeNumber === null || isSending) return;
    await onSendMessage(q);
  };

  return (
    <Card className="flex h-full min-h-[540px] flex-col">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 border-b border-[#262626] pb-3.5">
        <CardTitle>
          AI Tutor{activeNumber !== null ? ` · ${activeNumber}` : ""}
        </CardTitle>

        {messages.length > 0 && (
          <Button
            type="button"
            size="sm"
            variant="ghost"
            onClick={onClearConversation}
            disabled={isSending}
          >
            <Eraser className="h-3.5 w-3.5" />
            Clear
          </Button>
        )}
      </CardHeader>

      <CardContent className="flex flex-1 flex-col justify-between gap-3.5 p-4 sm:p-5">
        <div className="flex-1 space-y-3 overflow-y-auto pr-1 max-h-[450px]">
          {activeNumber === null ? (
            <div className="flex h-full min-h-[240px] items-center justify-center text-center text-sm text-[#A3A3A3]">
              Recognize a number to ask questions.
            </div>
          ) : messages.length === 0 ? (
            <div className="flex h-full min-h-[180px] items-center justify-center text-center text-sm text-[#A3A3A3]">
              Ask a question about {activeNumber} below.
            </div>
          ) : (
            messages.map((msg) => (
              <div
                key={msg.id}
                className={cn(
                  "flex",
                  msg.role === "user" ? "justify-end" : "justify-start"
                )}
              >
                <div
                  className={cn(
                    "max-w-[88%] space-y-2 rounded-xl px-3.5 py-2.5 text-sm leading-relaxed",
                    msg.role === "user"
                      ? "bg-[#A3E635] text-[#0D0D0D] font-medium"
                      : "border border-[#262626] bg-[#0D0D0D] text-white"
                  )}
                >
                  {msg.verified_calculation?.expression && (
                    <div className="rounded-md border border-[#A3E635]/30 bg-[#A3E635]/10 px-2.5 py-1 font-mono text-xs font-medium text-[#A3E635]">
                      {msg.verified_calculation.expression}
                    </div>
                  )}
                  <div className="whitespace-pre-wrap">{msg.content}</div>
                </div>
              </div>
            ))
          )}

          {isSending && (
            <div className="flex justify-start">
              <div className="flex items-center gap-2 rounded-xl border border-[#262626] bg-[#0D0D0D] px-3.5 py-2 text-xs text-[#A3A3A3]">
                <Loader2 className="h-3.5 w-3.5 animate-spin text-[#A3E635]" />
                Thinking...
              </div>
            </div>
          )}
          <div ref={scrollEndRef} />
        </div>

        {activeNumber !== null && suggestedQuestions.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {suggestedQuestions.map((q) => (
              <button
                key={q}
                type="button"
                disabled={isSending}
                onClick={() => handleSuggestion(q)}
                className="rounded-md border border-[#262626] bg-[#0D0D0D] px-2.5 py-1 text-xs text-[#A3A3A3] transition-colors hover:border-[#A3E635] hover:text-[#A3E635] disabled:opacity-50"
              >
                {q}
              </button>
            ))}
          </div>
        )}

        <form onSubmit={handleSubmit} className="flex items-center gap-2">
          <Input
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder={
              activeNumber !== null
                ? `Ask about ${activeNumber}...`
                : "Recognize a number first..."
            }
            disabled={activeNumber === null || isSending}
          />
          <Button
            type="submit"
            size="icon"
            disabled={activeNumber === null || !inputValue.trim() || isSending}
            aria-label="Send message"
          >
            <Send className="h-4 w-4" />
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
