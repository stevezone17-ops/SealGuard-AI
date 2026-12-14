"use client";

import { useEffect, useState } from "react";

type Inspection = {
  decision: string; score: number; threshold: number; latency_ms: number;
  version: string; model_id: string; heatmap?: string; mask?: string;
  dimensions: [number, number]; regions: {x:number; y:number; width:number; height:number}[];
};

export function VisualInspection() {
  const [models, setModels] = useState<string[]>([]);
  const [model, setModel] = useState("");
  const [file, setFile] = useState<File>();
  const [preview, setPreview] = useState("");
  const [message, setMessage] = useState("Checking model availability…");
  const [busy, setBusy] = useState(false);
  const [progress, setProgress] = useState(0);
  const [opacity, setOpacity] = useState(0.45);
  const [result, setResult] = useState<Inspection>();
  useEffect(() => {
    fetch("/api/vision/models").then(async response => {
      if (!response.ok) throw Error();
      const data = await response.json();
      setModels(data.models);
      setModel(data.models.length === 1 ? data.models[0] : "");
      setMessage(data.models.length ? "" : "Model unavailable. Benchmark evaluation is pending.");
    }).catch(() => setMessage("Inspection service unavailable."));
  }, []);
  useEffect(() => {
    return () => { if (preview) URL.revokeObjectURL(preview); };
  }, [preview]);
  function select(image?: File) {
    if (busy) return;
    setResult(undefined);
    setPreview("");
    setFile(undefined);
    if (!image) return;
    if (!["image/png", "image/jpeg", "image/webp"].includes(image.type) || image.size > 5242880) {
      setMessage("Choose a JPEG, PNG or WebP image up to 5 MiB.");
      return;
    }
    setFile(image);
    setPreview(URL.createObjectURL(image));
    setMessage(models.length ? "" : "Model unavailable.");
  }
  function inspect() {
    if (!file || !model || busy) return;
    setBusy(true); setResult(undefined); setProgress(0); setMessage("Uploading image…");
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/api/vision/inspect?model=" + encodeURIComponent(model));
    xhr.timeout = 60000;
    xhr.responseType = "json";
    xhr.upload.onprogress = e => { if (e.lengthComputable) setProgress(e.loaded / e.total); };
    xhr.upload.onload = () => setMessage("Running inspection…");
    xhr.onload = () => {
      if (xhr.status === 200 && xhr.response?.decision) {
        setResult(xhr.response); setMessage("");
      } else setMessage("Inspection unavailable or image rejected.");
    };
    xhr.onerror = xhr.ontimeout = () => setMessage("Inspection service unavailable.");
    xhr.onloadend = () => setBusy(false);
    xhr.send(file);
  }
  return <section className="panel vision-workspace">
    <p>Benchmark domain · MVTec AD metal_nut. Rubber seal inspection is unvalidated.</p>
    <label onDragOver={e => e.preventDefault()} onDrop={e => {
      e.preventDefault(); select(e.dataTransfer.files[0]);
    }}>Drop an image or select a file
      <input type="file" disabled={busy} accept="image/png,image/jpeg,image/webp"
        onChange={e => select(e.target.files?.[0])} />
    </label>
    {models.length > 0 && <label>Inspection model <select value={model} disabled={busy}
      onChange={e => {setResult(undefined); setModel(e.target.value);}}>
      <option value="" disabled>Choose a benchmark model</option>
      {models.map(id => <option key={id}>{id}</option>)}</select></label>}
    <button type="button" disabled={busy || !file || !model} onClick={inspect}>Inspect image</button>
    <p role="status">{message || result?.decision}</p>
    {busy && <progress aria-label="Upload progress" value={progress} max={1} />}
    <div className="vision-images">
      {preview && <figure><figcaption>Original image</figcaption>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={preview} alt="Uploaded component" /></figure>}
      {result?.heatmap && <figure><figcaption>Anomaly overlay</figcaption>
        <div className="vision-overlay">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={preview} alt="" />
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={result.heatmap} style={{opacity}} alt="Model anomaly heatmap" />
        </div><label>Overlay opacity <input type="range" min="0" max="1" step=".05"
          value={opacity} onChange={e => setOpacity(Number(e.target.value))} /></label></figure>}
      {result?.mask && <figure><figcaption>Estimated anomaly regions</figcaption>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={result.mask} alt="Thresholded anomaly mask" /></figure>}
    </div>
    {result && <dl><dt>Anomaly score</dt><dd>{result.score.toPrecision(4)}</dd>
      <dt>Decision threshold</dt><dd>{result.threshold.toPrecision(4)}</dd>
      <dt>Inference latency</dt><dd>{result.latency_ms.toFixed(1)} ms</dd>
      <dt>Model version</dt><dd>{result.model_id} · {result.version.slice(0, 12)}</dd></dl>}
  </section>;
}
