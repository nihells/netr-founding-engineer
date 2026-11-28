const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000"
).replace(/\/+$/, "");

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      Accept: "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    let message = `Request failed: HTTP ${response.status}`;

    try {
      const error = await response.json();

      if (typeof error.detail === "string") {
        message = error.detail;
      }
    } catch {
      // Preserve the HTTP error message.
    }

    throw new Error(message);
  }

  return response.json();
}

function buildQuery(filters = {}) {
  const params = new URLSearchParams();

  Object.entries(filters).forEach(([key, value]) => {
    if (value !== null && value !== undefined && value !== "") {
      params.set(key, value);
    }
  });

  const query = params.toString();

  return query ? `?${query}` : "";
}

export function getHealth(options = {}) {
  return request("/api/health", options);
}

export function getMetadata(options = {}) {
  return request("/api/metadata", options);
}

export function getDashboard(filters = {}, options = {}) {
  return request(`/api/dashboard${buildQuery(filters)}`, options);
}

export function getMetrics(filters = {}, options = {}) {
  return request(`/api/metrics${buildQuery(filters)}`, options);
}

export function getDataQuality(options = {}) {
  return request("/api/data-quality", options);
}
export function askAssistant(payload, options = {}) {
  return request("/api/ask", {
    ...options,
    method: "POST",
    headers: {
      ...options.headers,
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });
}