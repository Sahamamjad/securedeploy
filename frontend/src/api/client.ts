import axios from "axios";

/**
 * Empty baseURL uses same-origin requests — works with Vite dev proxy and nginx reverse proxy.
 */
export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "",
  timeout: 180_000,
  headers: { "Content-Type": "application/json" },
});

export function getErrorMessage(err: unknown): string {
  if (axios.isAxiosError(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail.map((d) => d.msg ?? "").join(" ") || err.message;
    }
    if (!err.response) return "Unable to reach the server. Check your connection or try again.";
    return "The request could not be completed. Please try again.";
  }
  if (err instanceof Error) return err.message;
  return "An unexpected error occurred.";
}
