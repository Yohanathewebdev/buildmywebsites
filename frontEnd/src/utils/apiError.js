export const OFFLINE_MESSAGE =
  "Server unreachable. The backend may be asleep. Please try again in a few seconds.";

export const getApiErrorMessage = (
  err,
  fallback = "Something went wrong. Please try again."
) => {
  if (!err?.response) return OFFLINE_MESSAGE;

  const data = err.response.data;

  if (typeof data === "string" && data) return data;
  if (typeof data?.detail === "string") return data.detail;

  if (data && typeof data === "object") {
    const messages = Object.entries(data).map(([field, value]) =>
      `${field}: ${Array.isArray(value) ? value.join(" ") : value}`
    );
    if (messages.length) return messages.join(" | ");
  }

  return fallback;
};
