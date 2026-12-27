import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MathVerse — AI Handwritten Number Recognition & Math Tutor",
  description:
    "Draw or upload multi-digit handwritten numbers, recognize them with a custom Keras MNIST CNN, inspect deterministic math breakdowns, and learn step-by-step with an AI Tutor.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="min-h-screen bg-[#0D0D0D] font-sans text-white">
        {children}
      </body>
    </html>
  );
}
