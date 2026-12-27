"use client";

import React from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import type { MathAnalysisResponse } from "@/lib/types";

interface NumberAnalysisPanelProps {
  analysis: MathAnalysisResponse | null;
  isLoading: boolean;
}

export function NumberAnalysisPanel({
  analysis,
  isLoading,
}: NumberAnalysisPanelProps) {
  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-3">
        <CardTitle>Number Analysis</CardTitle>
        {analysis && (
          <div className="flex items-center gap-1.5">
            <Badge variant={analysis.is_even ? "default" : "warning"}>
              {analysis.parity}
            </Badge>
            {analysis.is_prime && <Badge variant="success">Prime</Badge>}
          </div>
        )}
      </CardHeader>

      <CardContent>
        {isLoading && (
          <p className="text-sm text-[#A3A3A3]">Calculating...</p>
        )}

        {!analysis && !isLoading && (
          <p className="text-sm text-[#A3A3A3]">
            Recognize a number to view its properties.
          </p>
        )}

        {analysis && !isLoading && (
          <div className="space-y-4">
            <div className="grid gap-3 sm:grid-cols-2">
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-3">
                <p className="text-[11px] text-[#A3A3A3]">Expanded Form</p>
                <p className="mt-1 font-mono text-sm font-semibold text-[#A3E635]">
                  {analysis.expanded_form}
                </p>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-3">
                <p className="text-[11px] text-[#A3A3A3]">Word Form</p>
                <p className="mt-1 text-sm font-medium capitalize text-white">
                  {analysis.word_form}
                </p>
              </div>
            </div>

            <div className="overflow-hidden rounded-lg border border-[#262626]">
              <table className="w-full text-left text-xs">
                <thead className="bg-[#0D0D0D] text-[#A3A3A3]">
                  <tr>
                    <th className="px-3 py-2 font-medium">Digit</th>
                    <th className="px-3 py-2 font-medium">Place</th>
                    <th className="px-3 py-2 font-medium">Face Value</th>
                    <th className="px-3 py-2 font-medium">Place Value</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#262626] bg-[#171717]">
                  {analysis.place_values.map((pv) => (
                    <tr key={pv.position_from_right}>
                      <td className="px-3 py-2 font-mono text-sm font-semibold text-white">
                        {pv.digit}
                      </td>
                      <td className="px-3 py-2 text-[#A3A3A3]">
                        {pv.place_name}
                      </td>
                      <td className="px-3 py-2 font-mono text-[#A3A3A3]">
                        {pv.face_value}
                      </td>
                      <td className="px-3 py-2 font-mono font-semibold text-[#A3E635]">
                        {pv.place_value.toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-2.5">
                <p className="text-[11px] text-[#A3A3A3]">Digits</p>
                <p className="mt-0.5 font-mono text-sm font-semibold text-white">
                  {analysis.digit_count}
                </p>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-2.5">
                <p className="text-[11px] text-[#A3A3A3]">Digit Sum</p>
                <p className="mt-0.5 font-mono text-sm font-semibold text-white">
                  {analysis.digit_sum}
                </p>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-2.5">
                <p className="text-[11px] text-[#A3A3A3]">Square</p>
                <p className="mt-0.5 truncate font-mono text-sm font-semibold text-white">
                  {analysis.square.toLocaleString()}
                </p>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#0D0D0D] p-2.5">
                <p className="text-[11px] text-[#A3A3A3]">Cube</p>
                <p className="mt-0.5 truncate font-mono text-sm font-semibold text-white">
                  {analysis.cube !== null ? analysis.cube.toLocaleString() : "—"}
                </p>
              </div>
            </div>

            <div className="flex flex-col gap-2 rounded-lg border border-[#262626] bg-[#0D0D0D] p-3 sm:flex-row sm:items-center sm:justify-between">
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="mr-1 text-[11px] text-[#A3A3A3]">
                  Divisible by:
                </span>
                {Object.entries(analysis.divisibility).map(([div, ok]) => (
                  <Badge
                    key={div}
                    variant={ok ? "success" : "outline"}
                    className="font-mono text-[11px]"
                  >
                    {div}
                  </Badge>
                ))}
              </div>
              <div className="text-xs text-[#A3A3A3]">
                <span>Factors: </span>
                <span className="font-mono font-medium text-white">
                  {analysis.prime_factors.length > 0
                    ? analysis.prime_factors.join(" × ")
                    : "—"}
                </span>
              </div>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
