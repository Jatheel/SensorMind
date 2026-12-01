"use client";

import { useEffect, useState } from "react";
import {
  BrainCircuit,
  Server,
  CircleCheck,
  CircleX,
} from "lucide-react";

export default function Home() {
  const [status, setStatus] = useState("Connecting");

  useEffect(() => {
    const apiUrl =
      process.env.NEXT_PUBLIC_API_URL ??
      "http://127.0.0.1:8000";

    fetch(`${apiUrl}/api/health`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend unavailable");
        }

        return response.json();
      })
      .then((data) => {
        setStatus(
          data.status === "healthy"
            ? "Connected"
            : "Disconnected"
        );
      })
      .catch(() => {
        setStatus("Disconnected");
      });
  }, []);

  return (
    <main className="flex min-h-screen items-center
                     justify-center bg-[#080F1C]
                     p-6 text-white">

      <div className="w-full max-w-xl space-y-6">

        <div className="flex items-center gap-3">
          <BrainCircuit
            size={48}
            className="text-[#22D3C5]"
          />

          <h1 className="text-4xl font-bold">
            SensorMind
          </h1>
        </div>

        <h2 className="text-xl text-slate-300">
          Robotic Sensor Configuration Expert System
        </h2>

        <p className="text-slate-400">
          Intelligent sensing. Explainable decisions.
        </p>

        <div className="rounded-xl border
                        border-slate-800
                        bg-[#111C2E] p-6">

          <div className="flex items-center gap-3">
            <Server className="text-[#22D3C5]" />

            <h3 className="font-semibold">
              Backend connection
            </h3>
          </div>

          <div className="mt-4 flex items-center gap-2">

            {status === "Connected" ? (
              <CircleCheck className="text-green-400" />
            ) : status === "Disconnected" ? (
              <CircleX className="text-red-400" />
            ) : (
              <Server className="text-amber-400" />
            )}

            <span>{status}</span>

          </div>
        </div>

        <p className="text-sm text-slate-500">
          CM3610 · Expert Systems · Development v0.1
        </p>

      </div>

    </main>
  );
}