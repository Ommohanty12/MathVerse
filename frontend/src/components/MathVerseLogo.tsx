import React from "react";

interface MathVerseLogoProps {
  className?: string;
}

export function MathVerseLogo({ className = "h-8 w-8" }: MathVerseLogoProps) {
  return (
    <svg
      viewBox="0 0 40 40"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      aria-hidden="true"
    >
      {/* Carbon rounded emblem */}
      <rect
        x="1"
        y="1"
        width="38"
        height="38"
        rx="9"
        fill="#171717"
        stroke="#262626"
        strokeWidth="1.5"
      />

      {/* Vision segmentation corner brackets in Acid Lime */}
      <path
        d="M8.5 13V9.5C8.5 8.94772 8.94772 8.5 9.5 8.5H13"
        stroke="#A3E635"
        strokeWidth="1.75"
        strokeLinecap="round"
      />
      <path
        d="M27 8.5H30.5C31.0523 8.5 31.5 8.94772 31.5 9.5V13"
        stroke="#A3E635"
        strokeWidth="1.75"
        strokeLinecap="round"
      />
      <path
        d="M8.5 27V30.5C8.5 31.0523 8.94772 31.5 9.5 31.5H13"
        stroke="#A3E635"
        strokeWidth="1.75"
        strokeLinecap="round"
      />
      <path
        d="M27 31.5H30.5C31.0523 31.5 31.5 31.0523 31.5 30.5V27"
        stroke="#A3E635"
        strokeWidth="1.75"
        strokeLinecap="round"
      />

      {/* Stylized geometric M / vector stroke */}
      <path
        d="M12.5 27V14.5L20 22.5L27.5 14.5V27"
        stroke="#FFFFFF"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeLinejoin="round"
      />

      {/* Vivid Rose focal node */}
      <circle cx="20" cy="22.5" r="2.2" fill="#F43F5E" />
    </svg>
  );
}
