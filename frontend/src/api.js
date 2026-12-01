const BASE_URL = "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    throw new Error(`Request failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getApplications: (params = {}) => {
    const qs = new URLSearchParams(params).toString();
    return request(`/applications/${qs ? `?${qs}` : ""}`);
  },
  getApplication: (id) => request(`/applications/${id}`),
  createApplication: (data) =>
    request("/applications/", { method: "POST", body: JSON.stringify(data) }),
  updateApplication: (id, data) =>
    request(`/applications/${id}`, { method: "PATCH", body: JSON.stringify(data) }),
  deleteApplication: (id) =>
    request(`/applications/${id}`, { method: "DELETE" }),
  getCompanies: () => request("/companies/"),
  createCompany: (data) =>
    request("/companies/", { method: "POST", body: JSON.stringify(data) }),
  getStats: () => request("/stats/"),
};
