"use client";

export default function DashboardError({ reset }: { reset: () => void }) {
  return (
    <section className="shell py-8" role="alert">
      <h1>Dashboard unavailable</h1>
      <button className="mt-4 underline" onClick={reset}>Try again</button>
    </section>
  );
}
