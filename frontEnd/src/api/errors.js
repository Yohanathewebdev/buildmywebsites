// Shared helpers for turning API/network failures into messages we can show.

const joinMessages = (value) => {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.map(joinMessages).filter(Boolean).join(" ");
  if (value && typeof value === "object") {
    return Object.entries(value)
      .map(([field, detail]) => `${field}: ${joinMessages(detail)}`)
      .join(" | ");
  }
  return "";
};

/**
 * Extracts a human readable message from an axios error, a fetch error or a
 * plain Error, falling back to `fallback` when the cause is unknown.
 */
export function getErrorMessage(err, fallback = "Something went wrong. Please try again.") {
  if (!err) return fallback;

  const response = err.response;
  if (!response) {
    if (err.code === "ECONNABORTED") {
      return "The request timed out. Please try again.";
    }
    if (err.request || err.message === "Network Error") {
      return "Server unreachable. Please check your connection and try again.";
    }
    return err.message || fallback;
  }

  const data = response.data;
  const detail = joinMessages(data?.detail ?? data);
  if (detail) return detail;

  if (response.status === 401) return "Your session has expired. Please log in again.";
  if (response.status === 403) return "You are not allowed to perform this action.";
  if (response.status === 404) return "The requested resource was not found.";

  return `${fallback} (HTTP ${response.status})`;
}

/** Logs an error with a stable prefix so failures are never swallowed silently. */
export function logError(context, err) {
  console.error(`[${context}]`, err?.response?.data ?? err);
}
