import { Panel } from "./dashboard-panel";
import { BenchmarkPrediction } from "./benchmark-prediction";

type Model = {
  id: string; status: string; classes: number[]; limitation?: string;
  dataset?: string; family?: string; version?: string; macro_f1?: number;
  balanced_accuracy?: number; confusion_matrix?: number[][]; evaluation_classes?: number[];
};

async function localValue<T>(endpoint: string, fallback: T): Promise<T> {
  try {
    const base = process.env.SEALGUARD_API_URL ?? "http://127.0.0.1:8000";
    const response = await fetch(new URL("/api/v1/models" + endpoint, base), {
      cache: "no-store", signal: AbortSignal.timeout(2500), redirect: "error",
    });
    return response.ok ? await response.json() as T : fallback;
  } catch {
    return fallback;
  }
}

export async function BenchmarkModule({ module }: { module: string }) {
  if (module === "explainable-ai") {
    const report = await localValue<{ method?: string; global?: Record<string, number> }>(
      "/explanations", {},
    );
    return <Panel title="AI4I feature importance">{report.global ? <>
      <p>Validation permutation importance measures average precision decrease.</p>
      <ul className="mt-2 space-y-1">
        {Object.entries(report.global).sort((a, b) => b[1] - a[1]).map(([key, value]) =>
          <li key={key}>{key} {value.toFixed(3)}</li>)}
      </ul>
    </> : <p>Explanation report unavailable.</p>}</Panel>;
  }
  const hydraulic = module === "condition-monitoring";
  const [models, cycles] = await Promise.all([
    localValue<Model[]>("", []),
    hydraulic ? localValue<number[]>("/hydraulic/samples", []) : Promise.resolve([]),
  ]);
  if (module === "model-performance") {
    return <Panel title="Held-out model results">
      <p>Original chronological test partitions. Grouped field validation remains pending.</p>
      {models.filter(model => model.macro_f1 != null).map(model => <article key={model.id}
        className="mt-4 border-t pt-4">
        <h2>{model.id}</h2>
        <p>{model.dataset} · {model.family} · {model.version} · {model.status}</p>
        <p>Macro F1 {model.macro_f1?.toFixed(3)} · Balanced accuracy {
          model.balanced_accuracy?.toFixed(3)}</p>
        <p>{model.limitation}</p>
        {model.confusion_matrix && model.evaluation_classes ? <details>
          <summary>Confusion matrix</summary>
          <table>
            <caption>Observed rows and predicted columns</caption>
            <thead><tr><th scope="col">Class</th>{model.evaluation_classes.map(label =>
              <th key={label} scope="col">{label}</th>)}</tr></thead>
            <tbody>{model.confusion_matrix.map((row, index) =>
              <tr key={index}><th scope="row">{model.evaluation_classes?.[index]}</th>
                {row.map((value, column) => <td key={column}>{value}</td>)}</tr>)}</tbody>
          </table>
        </details> : null}
      </article>)}
      {models.some(model => model.macro_f1 != null) ? null : <p>Evaluation reports unavailable.</p>}
    </Panel>;
  }
  const available = models.filter(model => hydraulic ?
    model.id.startsWith("hydraulic-") && model.id !== "hydraulic-anomaly" : model.id === "ai4i");
  return <Panel title={hydraulic ? "Hydraulic benchmark" : "AI4I prediction"}>
    <BenchmarkPrediction hydraulic={hydraulic} models={available} cycles={cycles} />
  </Panel>;
}
