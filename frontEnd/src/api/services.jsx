// src/api/services.js
const SERVICES_URL =
  "https://buildmywebsites-production.up.railway.app/api/services/";

async function readErrorDetail(response) {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return body.detail;
  } catch {
    // Body was empty or not JSON; fall back to the status text below.
  }
  return response.statusText;
}

export async function fetchServices(token = null) {
  const headers = token ? { Authorization: `Token ${token}` } : {};

  let response;
  try {
    response = await fetch(SERVICES_URL, { headers });
  } catch (err) {
    console.error("[fetchServices] network failure", err);
    throw new Error(
      "Server unreachable. Please check your connection and try again."
    );
  }

  if (!response.ok) {
    const detail = await readErrorDetail(response);
    const error = new Error(
      `Failed to load services (HTTP ${response.status})${detail ? `: ${detail}` : ""}`
    );
    error.status = response.status;
    console.error("[fetchServices]", error);
    throw error;
  }

  try {
    return await response.json();
  } catch (err) {
    console.error("[fetchServices] invalid JSON response", err);
    throw new Error("Received an invalid response from the server.");
  }
}
