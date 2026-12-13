"use client";

import { useState, type FormEvent } from "react";

const fields = [
  ["air_temperature_k", "Air temperature (K)", 0.01, 1000],
  ["process_temperature_k", "Process temperature (K)", 0.01, 1000],
  ["rotational_speed_rpm", "Rotational speed (rpm)", 1, 100000],
  ["torque_nm", "Torque (Nm)", 0.01, 10000],
  ["tool_wear_min", "Tool wear (min)", 1, 100000],
] as const;

type Model = { id: string; status: string; classes: number[]; limitation?: string };
type Prediction = {
  predicted_class: number | null;
  category: string | null;
  probabilities: Record<string, number> | null;
  version: string;
  explanation: { method: string; contributions: Record<string, number> } | null;
};

export function BenchmarkPrediction({ hydraulic, models, cycles }: {
  hydraulic: boolean; models: Model[]; cycles: number[];
}) {
  const [modelId, setModelId] = useState(models.find(model => model.status === "ready")?.id ?? "");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<Prediction | null>(null);
  const model = models.find(model => model.id === modelId);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const data = new FormData(event.currentTarget);
    const body = hydraulic ? { model: modelId, cycle_id: Number(data.get("cycle_id")) } : {
      product_type: data.get("product_type"),
      ...Object.fromEntries(fields.map(([key]) => [key, Number(data.get(key))])),
    };
    setPending(true);
    setError("");
    setResult(null);
    try {
      const response = await fetch("/api/benchmark/" + (hydraulic ? "hydraulic" : "ai4i"), {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body),
      });
      if (!response.ok) throw new Error(response.status === 422 ?
        "Check the measurement values and units." : "The model is currently unavailable.");
      setResult(await response.json());
    } catch (error) {
      setError(error instanceof Error ? error.message : "Prediction failed.");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="space-y-5">
      <p>{hydraulic ? "Controlled rig benchmark using validated development cycles." :
        "Synthetic AI4I benchmark for maintenance research."}</p>
      {model?.status !== "ready" ? <p>Prediction model unavailable.</p> : null}
      <form onSubmit={submit} className="grid gap-3">
        {hydraulic ? <>
          <label className="grid gap-1">Component model
            <select className="rounded border p-2" value={modelId} onChange={event => {
              setModelId(event.target.value);
              setResult(null);
            }}>
              {models.map(item => <option key={item.id} value={item.id}>
                {item.id.replace("hydraulic-", "").replaceAll("-", " ")}
              </option>)}
            </select>
          </label>
          <p>{model?.limitation} {model?.classes.length ? "Supported labels " + model.classes.join(", ") : ""}</p>
          <label className="grid gap-1">Validation cycle
            <select className="rounded border p-2" name="cycle_id" required>
              {cycles.map(cycle => <option key={cycle} value={cycle}>{cycle}</option>)}
            </select>
          </label>
        </> : <>
          <label className="grid gap-1">Product type
            <select className="rounded border p-2" name="product_type" required>
              {["L", "M", "H"].map(type => <option key={type}>{type}</option>)}
            </select>
          </label>
          {fields.map(([key, label, step, maximum]) => (
            <label key={key} className="grid gap-1">{label}
              <input className="rounded border p-2" name={key} required type="number"
                step={step} min={key.endsWith("_k") ? 0.01 : 0} max={maximum} />
            </label>
          ))}
        </>}
        <button className="rounded border p-2 disabled:opacity-60" type="submit"
          disabled={pending || model?.status !== "ready" || (hydraulic && cycles.length === 0)}>
          {pending ? "Running prediction…" : "Run prediction"}
        </button>
      </form>
      {error ? <p role="alert">{error}</p> : null}
      {result ? <div role="status" className="space-y-2">
        <p>{result.category ?? "Predicted component condition"}</p>
        {result.predicted_class === null ? null : <p>Predicted class {result.predicted_class}</p>}
        {!hydraulic && result.probabilities ? <p>Calibrated failure probability {
          (result.probabilities["1"] * 100).toFixed(1)}%</p> : null}
        <p>Model version {result.version}</p>
        {result.explanation ? <details>
          <summary>{result.explanation.method}</summary>
          <ul>{Object.entries(result.explanation.contributions).map(([name, amount]) =>
            <li key={name}>{name} {amount.toFixed(3)}</li>)}</ul>
        </details> : null}
      </div> : null}
    </div>
  );
}
