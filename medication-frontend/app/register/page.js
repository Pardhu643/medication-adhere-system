"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";

export default function Register() {
  const [form, setForm] = useState({});

  const handleRegister = async () => {
    try {
      await apiFetch("/auth/register", {
        method: "POST",
        body: JSON.stringify(form),
        headers: { "Content-Type": "application/json" },
      });

      alert("Registered successfully");
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <div>
      <h2>Register</h2>
      <input placeholder="Name" onChange={e => setForm({ ...form, name: e.target.value })} />
      <input placeholder="Email" onChange={e => setForm({ ...form, email: e.target.value })} />
      <input placeholder="Password" type="password" onChange={e => setForm({ ...form, password: e.target.value })} />
      <input placeholder="Phone" onChange={e => setForm({ ...form, phone: e.target.value })} />
      <button onClick={handleRegister}>Register</button>
    </div>
  );
}