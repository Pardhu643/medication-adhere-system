"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";

export default function Upload() {
  const [file, setFile] = useState(null);

  const handleUpload = async () => {
    const formData = new FormData();
    formData.append("file", file);

    const token = localStorage.getItem("token");

    await fetch("http://127.0.0.1:8000/upload-prescription", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
      },
      body: formData,
    });

    alert("Uploaded successfully");
  };

  return (
    <div>
      <h2>Upload Prescription</h2>
      <input type="file" onChange={e => setFile(e.target.files[0])} />
      <button onClick={handleUpload}>Upload</button>
    </div>
  );
}