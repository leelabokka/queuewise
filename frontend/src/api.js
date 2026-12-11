import Cookies from "js-cookie";
export const BASE_URL = import.meta.env.VITE_API_BASE_URL;
export const apiUrl = (path) => `${BASE_URL}${path}`;
export const getAccessToken = () => Cookies.get("jwt_token");
export const saveTokens = (data) => {
  Cookies.set("jwt_token", data.access, { expires: 30 });
  Cookies.set("refresh_token", data.refresh, { expires: 30 });
};
export const clearTokens = () => { Cookies.remove("jwt_token"); Cookies.remove("refresh_token"); };
export async function apiFetch(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(apiUrl(path), { ...options, headers });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.detail || Object.values(data).flat().join(" ") || "Request failed");
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
}
export function todayISO() {
  const d = new Date();
  const pad = n => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
}
