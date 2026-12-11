import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Merge Tailwind class names safely — clsx handles conditional/array
 * class logic, tailwind-merge resolves conflicting utility classes
 * (e.g. "p-2 p-4" -> "p-4") so the last one wins as expected.
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
