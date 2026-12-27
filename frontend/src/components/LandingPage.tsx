import React from "react";
import Link from "next/link";
import {
  ArrowRight,
  Calculator,
  Cpu,
  MessageSquareText,
  PenTool,
  ScanLine,
  UploadCloud,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";

const STEPS = [
  {
    num: "01",
    title: "Draw or Upload",
    text: "Sketch multi-digit numbers on the canvas or drop in a handwritten image.",
    icon: PenTool,
  },
  {
    num: "02",
    title: "Segment Digits",
    text: "OpenCV isolates each digit left-to-right and normalizes it to 28×28 grayscale.",
    icon: ScanLine,
  },
  {
    num: "03",
    title: "CNN Prediction",
    text: "Our custom Keras MNIST CNN classifies every digit with per-digit confidence.",
    icon: Cpu,
  },
  {
    num: "04",
    title: "Math & AI Tutor",
    text: "Python computes exact arithmetic and place values; Gemini explains each step.",
    icon: MessageSquareText,
  },
];

const FEATURES = [
  {
    title: "Multi-Digit Reconstruction",
    text: "Handles single and multi-digit numbers like 67, 125, 908, and 2048, while flagging touching digits clearly.",
    icon: ScanLine,
    accent: "text-[#A3E635] border-[#A3E635]/30 bg-[#A3E635]/10",
  },
  {
    title: "Canvas & Image Upload",
    text: "Draw with pen, eraser, brush sizes, and undo history—or drag and drop PNG, JPG, or WEBP photos.",
    icon: UploadCloud,
    accent: "text-[#F43F5E] border-[#F43F5E]/30 bg-[#F43F5E]/10",
  },
  {
    title: "Deterministic Python Math",
    text: "Zero LLM arithmetic guesswork. Place value, expanded form, parity, squares, cubes, and divisibility are computed in Python.",
    icon: Calculator,
    accent: "text-[#A3E635] border-[#A3E635]/30 bg-[#A3E635]/10",
  },
  {
    title: "Context-Aware AI Tutor",
    text: "Ask natural follow-up questions in conversation—such as adding 3, multiplying by 5, or practicing similar problems.",
    icon: MessageSquareText,
    accent: "text-[#F43F5E] border-[#F43F5E]/30 bg-[#F43F5E]/10",
  },
];

export function LandingPage() {
  return (
    <main className="w-full flex-1 bg-[#0D0D0D] text-white">
      {/* Hero Section */}
      <section className="border-b border-[#262626]">
        <div className="mx-auto grid max-w-6xl items-center gap-10 px-4 py-16 sm:px-6 sm:py-24 lg:grid-cols-12">
          <div className="space-y-6 lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-[#262626] bg-[#171717] px-3 py-1 text-xs font-medium text-[#A3E635]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#A3E635]" />
              Keras MNIST CNN · Python Math Engine · Gemini Tutor
            </div>

            <h1 className="text-4xl font-bold tracking-[-0.03em] text-white sm:text-5xl lg:text-[3.5rem] lg:leading-[1.08]">
              Handwritten numbers,{" "}
              <span className="text-[#A3E635]">recognized</span> &amp; explained.
            </h1>

            <p className="max-w-xl text-base leading-relaxed text-[#A3A3A3] sm:text-lg">
              Draw or upload multi-digit handwritten numbers. MathVerse segments
              every digit with OpenCV, predicts it with a custom CNN, computes
              verified properties in Python, and tutors you step by step.
            </p>

            <div className="flex flex-wrap items-center gap-3 pt-1">
              <Button asChild size="lg">
                <Link href="/workspace">
                  Start Recognizing
                  <ArrowRight className="h-4 w-4" />
                </Link>
              </Button>
              <Button asChild variant="outline" size="lg">
                <a href="#how-it-works">How It Works</a>
              </Button>
            </div>
          </div>

          {/* Interactive Pipeline Preview */}
          <div className="lg:col-span-5">
            <Card className="p-5 sm:p-6">
              <div className="flex items-center justify-between border-b border-[#262626] pb-3">
                <span className="text-xs font-medium text-[#A3A3A3]">
                  Example Pipeline
                </span>
                <span className="rounded border border-[#A3E635]/30 bg-[#A3E635]/10 px-2 py-0.5 font-mono text-[11px] font-medium text-[#A3E635]">
                  67 → Verified
                </span>
              </div>

              <div className="mt-4 grid grid-cols-2 gap-3">
                <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-4">
                  <p className="text-[11px] text-[#A3A3A3]">Canvas Input</p>
                  <div className="mt-2 flex h-20 items-center justify-center rounded border border-dashed border-[#262626]">
                    <span className="font-mono text-4xl font-bold tracking-widest text-white">
                      67
                    </span>
                  </div>
                </div>

                <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-4">
                  <p className="text-[11px] text-[#A3A3A3]">CNN Output</p>
                  <p className="mt-2 font-mono text-3xl font-bold text-[#A3E635]">
                    67
                  </p>
                  <p className="mt-1 font-mono text-xs text-[#A3A3A3]">
                    60 + 7 · Odd · Prime
                  </p>
                </div>
              </div>

              <div className="mt-3 space-y-2 rounded-lg border border-[#262626] bg-[#0D0D0D] p-3.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-[#A3A3A3]">Question:</span>
                  <span className="font-medium text-white">
                    &ldquo;What if I add 3?&rdquo;
                  </span>
                </div>
                <div className="flex items-center justify-between border-t border-[#262626] pt-2">
                  <span className="text-[#A3A3A3]">Python Engine:</span>
                  <span className="font-mono font-semibold text-[#A3E635]">
                    67 + 3 = 70
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-[#A3A3A3]">Place value of 6:</span>
                  <span className="font-mono font-semibold text-[#F43F5E]">
                    60 (Tens)
                  </span>
                </div>
              </div>
            </Card>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section
        id="how-it-works"
        className="mx-auto max-w-6xl px-4 py-16 sm:px-6"
      >
        <div className="max-w-xl">
          <p className="text-xs font-semibold uppercase tracking-wider text-[#A3E635]">
            Pipeline
          </p>
          <h2 className="mt-2 text-2xl font-bold tracking-[-0.02em] text-white sm:text-3xl">
            How MathVerse Works
          </h2>
          <p className="mt-2 text-sm text-[#A3A3A3]">
            From raw strokes on screen to verified mathematical explanations in
            four steps.
          </p>
        </div>

        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((step) => {
            const Icon = step.icon;
            return (
              <Card key={step.num}>
                <CardContent className="p-5">
                  <div className="flex items-center justify-between">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#262626] bg-[#0D0D0D] text-[#A3E635]">
                      <Icon className="h-4 w-4" />
                    </div>
                    <span className="font-mono text-xs font-semibold text-[#F43F5E]">
                      {step.num}
                    </span>
                  </div>
                  <h3 className="mt-4 text-sm font-semibold text-white">
                    {step.title}
                  </h3>
                  <p className="mt-1.5 text-sm leading-relaxed text-[#A3A3A3]">
                    {step.text}
                  </p>
                </CardContent>
              </Card>
            );
          })}
        </div>
      </section>

      {/* Features */}
      <section className="border-t border-[#262626]">
        <div className="mx-auto max-w-6xl px-4 py-16 sm:px-6">
          <div className="max-w-xl">
            <p className="text-xs font-semibold uppercase tracking-wider text-[#F43F5E]">
              Capabilities
            </p>
            <h2 className="mt-2 text-2xl font-bold tracking-[-0.02em] text-white sm:text-3xl">
              Built for Real Recognition &amp; Math Reasoning
            </h2>
          </div>

          <div className="mt-8 grid gap-4 sm:grid-cols-2">
            {FEATURES.map((feat) => {
              const Icon = feat.icon;
              return (
                <Card key={feat.title}>
                  <CardContent className="flex gap-4 p-5">
                    <div
                      className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-lg border ${feat.accent}`}
                    >
                      <Icon className="h-5 w-5" />
                    </div>
                    <div>
                      <h3 className="text-sm font-semibold text-white">
                        {feat.title}
                      </h3>
                      <p className="mt-1 text-sm leading-relaxed text-[#A3A3A3]">
                        {feat.text}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* Bottom CTA */}
      <section className="mx-auto max-w-6xl px-4 pb-16 sm:px-6">
        <Card className="p-8 sm:p-10">
          <div className="flex flex-col items-start justify-between gap-6 sm:flex-row sm:items-center">
            <div className="space-y-1.5">
              <h2 className="text-xl font-bold tracking-[-0.02em] text-white sm:text-2xl">
                Try it with your own handwriting
              </h2>
              <p className="text-sm text-[#A3A3A3]">
                Draw 67, 125, 908, or 2048 in the workspace and explore the math
                live.
              </p>
            </div>
            <Button asChild size="lg">
              <Link href="/workspace">
                Open Workspace
                <ArrowRight className="h-4 w-4" />
              </Link>
            </Button>
          </div>
        </Card>
      </section>
    </main>
  );
}
