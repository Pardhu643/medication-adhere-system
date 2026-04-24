const API = "http://127.0.0.1:8000";

export const registerUser = (data) =>
  fetch(`${API}/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  }).then(res => res.json());

export const loginUser = (data) =>
  fetch(`${API}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  }).then(res => res.json());

export const uploadPrescription = (formData) =>
  fetch(`${API}/upload-prescription`, {
    method: "POST",
    body: formData,
  }).then(res => res.json());