import { useEffect, useState, useRef } from "react";
import { getScraperStatus, startScraper, stopScraper } from "../lib/api";
import type { ScraperStatus } from "../lib/types";
import Breadcrumb from "../components/Breadcrumb";

export default function Scraper() {
  const [status, setStatus] = useState<ScraperStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const pollRef = useRef<ReturnType<typeof setInterval>>(undefined);

  // Fetch status
  async function fetchStatus() {
    try {
      const s = await getScraperStatus();
      setStatus(s);
      setError("");
    } catch {
      setError("Cannot connect to backend.");
    }
  }

  // Poll while running
  useEffect(() => {
    fetchStatus();
    return () => clearInterval(pollRef.current);
  }, []);

  useEffect(() => {
    if (status?.state === "running") {
      pollRef.current = setInterval(fetchStatus, 2000);
    } else {
      clearInterval(pollRef.current);
    }
    return () => clearInterval(pollRef.current);
  }, [status?.state]);

  async function handleStart() {
    setLoading(true);
    try {
      await startScraper();
      await fetchStatus();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to start");
    }
    setLoading(false);
  }

  async function handleStop() {
    setLoading(true);
    try {
      await stopScraper();
      await fetchStatus();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Failed to stop");
    }
    setLoading(false);
  }

  const isRunning = status?.state === "running";
  const isStopping = status?.state === "stopping";

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
      <Breadcrumb items={[{ label: "Home", to: "/" }, { label: "Scraper" }]} />

      <div className="mb-8">
        <h1 className="font-display text-3xl sm:text-4xl font-bold text-gray-900 mb-2">
          Web Scraper
        </h1>
        <p className="text-gray-500 text-sm sm:text-base">
          Collects vendor data from Sulekha, IndiaMART, and Yellow Pages. When web scraping returns
          no results, falls back to <span className="font-medium text-gray-700">NVIDIA Nemotron</span> AI to generate local business data.
        </p>
      </div>

      {/* LLM status banner */}
      <div className="mb-6 flex items-start gap-3 p-4 rounded-xl border bg-white shadow-sm border-gray-100">
        <div className="mt-0.5 w-2.5 h-2.5 rounded-full shrink-0 bg-amber-400" />
        <div>
          <p className="text-sm font-semibold text-gray-700">AI Fallback (NVIDIA Nemotron)</p>
          <p className="text-xs text-gray-500 mt-0.5">
            Set the <code className="bg-gray-100 px-1 py-0.5 rounded text-gray-700">LLM_API_KEY</code> environment variable on the backend to enable AI-generated vendor data when scraping fails.
            Get a free key at <span className="text-primary-600">build.nvidia.com</span>.
          </p>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
          {error}
        </div>
      )}

      {/* Controls */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 sm:p-8 mb-6">
        <div className="flex flex-col sm:flex-row items-start sm:items-center gap-4 mb-6">
          <div className="flex gap-3">
            <button
              onClick={handleStart}
              disabled={isRunning || isStopping || loading}
              className="px-6 py-2.5 bg-gradient-to-r from-primary-500 to-primary-600 text-white font-semibold rounded-xl hover:from-primary-600 hover:to-primary-700 disabled:opacity-40 disabled:cursor-not-allowed transition-all shadow-sm text-sm"
            >
              {isRunning ? "Running..." : "Start Scraper"}
            </button>
            <button
              onClick={handleStop}
              disabled={!isRunning || loading}
              className="px-6 py-2.5 bg-white border border-gray-200 text-gray-700 font-semibold rounded-xl hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-all text-sm"
            >
              {isStopping ? "Stopping..." : "Stop"}
            </button>
          </div>
          {status && (
            <StatusBadge state={status.state} />
          )}
        </div>

        {/* Progress */}
        {status && (isRunning || isStopping || status.state === "completed" || status.state === "stopped") && (
          <div className="space-y-4">
            {/* Progress bar */}
            <div>
              <div className="flex justify-between text-sm text-gray-500 mb-1.5">
                <span>Progress</span>
                <span>{status.progress}%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-3 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all duration-500 ${
                    isRunning
                      ? "bg-gradient-to-r from-primary-400 to-primary-600"
                      : status.state === "completed"
                      ? "bg-green-500"
                      : "bg-gray-400"
                  }`}
                  style={{ width: `${Math.min(status.progress, 100)}%` }}
                />
              </div>
            </div>

            {/* Current task */}
            {status.current_task && (
              <p className="text-sm text-gray-500">
                <span className="inline-block w-2 h-2 bg-primary-500 rounded-full mr-2 animate-pulse" />
                Scraping: <span className="font-medium text-gray-700">{status.current_task}</span>
              </p>
            )}

            {/* Stats */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <StatCard label="Tasks" value={`${status.completed_tasks}/${status.total_tasks}`} />
              <StatCard label="Found" value={status.vendors_found} />
              <StatCard label="Saved" value={status.vendors_saved} color="text-green-600" />
              <StatCard label="Skipped" value={status.vendors_skipped} color="text-gray-400" />
            </div>

            {/* Timestamps */}
            <div className="flex flex-wrap gap-4 text-xs text-gray-400 pt-2 border-t border-gray-100">
              {status.started_at && (
                <span>Started: {new Date(status.started_at).toLocaleString()}</span>
              )}
              {status.finished_at && (
                <span>Finished: {new Date(status.finished_at).toLocaleString()}</span>
              )}
            </div>
          </div>
        )}
      </div>

      {/* Errors */}
      {status && status.errors.length > 0 && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6 sm:p-8">
          <h3 className="text-sm font-semibold text-gray-900 mb-3">
            Errors ({status.errors.length})
          </h3>
          <div className="max-h-64 overflow-y-auto space-y-1.5">
            {status.errors.map((err, i) => (
              <p key={i} className="text-xs text-red-600 font-mono bg-red-50 px-3 py-2 rounded-lg break-all">
                {err}
              </p>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function StatusBadge({ state }: { state: string }) {
  const styles: Record<string, string> = {
    idle: "bg-gray-100 text-gray-600",
    running: "bg-primary-50 text-primary-700",
    stopping: "bg-amber-50 text-amber-700",
    completed: "bg-green-50 text-green-700",
    stopped: "bg-gray-100 text-gray-600",
    error: "bg-red-50 text-red-700",
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-semibold uppercase tracking-wider ${styles[state] || styles.idle}`}>
      {state === "running" && (
        <span className="w-1.5 h-1.5 bg-primary-500 rounded-full animate-pulse" />
      )}
      {state}
    </span>
  );
}

function StatCard({ label, value, color }: { label: string; value: string | number; color?: string }) {
  return (
    <div className="bg-warm-50 rounded-xl p-3 text-center">
      <p className={`text-xl sm:text-2xl font-bold ${color || "text-gray-900"}`}>{value}</p>
      <p className="text-xs text-gray-400 mt-0.5">{label}</p>
    </div>
  );
}
