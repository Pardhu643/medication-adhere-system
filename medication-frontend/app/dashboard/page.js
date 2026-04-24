"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";

export default function Dashboard() {
  const [reminders, setReminders] = useState([]);

  useEffect(() => {
    loadReminders();
  }, []);

  const loadReminders = async () => {
    try {
      const res = await apiFetch("/reminders");
      setReminders(res);
    } catch (err) {
      alert(err.message);
    }
  };

  return (
    <div>
      <h2>My Reminders</h2>

      {reminders.map((r, i) => (
        <div key={i}>
          💊 {r.medicine} → {r.schedule?.join(", ")}
        </div>
      ))}
    </div>
  );
}