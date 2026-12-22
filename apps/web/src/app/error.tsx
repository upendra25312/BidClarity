"use client";
export default function ErrorPage({ reset }: { reset: () => void }) {
  return (
    <div className="page">
      <h1>The workspace could not load</h1>
      <p>Check that the local API is running.</p>
      <button type="button" onClick={reset}>
        Try again
      </button>
    </div>
  );
}
