import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";
import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded-md border px-2 py-0.5 text-xs font-medium transition-colors",
  {
    variants: {
      variant: {
        default: "border-[#A3E635]/30 bg-[#A3E635]/10 text-[#A3E635]",
        secondary: "border-[#262626] bg-[#202020] text-[#A3A3A3]",
        success: "border-[#A3E635]/35 bg-[#A3E635]/15 text-[#A3E635]",
        warning: "border-[#F43F5E]/35 bg-[#F43F5E]/10 text-[#FB7185]",
        destructive: "border-[#F43F5E]/40 bg-[#F43F5E]/15 text-[#F43F5E]",
        outline: "border-[#262626] bg-[#0D0D0D] text-[#A3A3A3]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  }
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}

export { Badge, badgeVariants };
