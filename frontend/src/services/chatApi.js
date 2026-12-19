const defaultApiBaseUrl = import.meta.env.DEV
  ? "http://localhost:8000"
  : "https://smartquery-production-33efae80.up.railway.app";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl)
  .replace(/\/+$/, "");

// Matches backend/api.py: POST /api/chat with { query }.
export async function sendQuery(query) {
  let response;

  try {
    response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query }),
    });
  } catch {
    throw new Error(
      "Cannot connect to the backend. Start your FastAPI server and check the API URL."
    );
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || data.message || `Backend error (${response.status}).`);
  }

  if (typeof data.answer !== "string") {
    throw new Error("The backend response must contain an 'answer' string.");
  }

  return data;
}
