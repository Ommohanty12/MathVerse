"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { MathVerseLogo } from "@/components/MathVerseLogo";
import { cn } from "@/lib/utils";

export function Navbar() {
  const pathname = usePathname();

  return (
    <header className="sticky top-0 z-40 w-full border-b border-[#262626] bg-[#0D0D0D]/95 backdrop-blur-sm">
      <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4 sm:px-6">
        <Link href="/" className="flex items-center gap-2.5 group">
          <MathVerseLogo className="h-8 w-8 transition-transform group-hover:scale-105" />
          <span className="text-base font-semibold tracking-[-0.02em] text-white">
            Math<span className="text-[#A3E635]">Verse</span>
          </span>
        </Link>

        <nav className="flex items-center gap-1.5">
          <Link
            href="/"
            className={cn(
              "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
              pathname === "/"
                ? "bg-[#171717] text-[#A3E635] border border-[#262626]"
                : "text-[#A3A3A3] hover:text-white"
            )}
          >
            Home
          </Link>

          <Link
            href="/workspace"
            className={cn(
              "rounded-md px-3 py-1.5 text-sm font-medium transition-colors",
              pathname === "/workspace"
                ? "bg-[#171717] text-[#A3E635] border border-[#262626]"
                : "text-[#A3A3A3] hover:text-white"
            )}
          >
            Workspace
          </Link>
        </nav>
      </div>
    </header>
  );
}
