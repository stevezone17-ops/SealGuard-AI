"use client";

import { useEffect, useRef, useState } from "react";

type Inspection = {
  heatmap_scale?:{minimum:number;maximum:number;data_minimum:number;data_maximum:number;normalization:string;colormap:string;calibrated_probability:boolean;pixel_threshold:number;legend_png:string;colors:{position:number;hex:string}[]};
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
  const [zoom,setZoom] = useState(1);
  const [showHeatmap,setShowHeatmap] = useState(true);
  const [showMask,setShowMask] = useState(true);
  const upload=useRef<XMLHttpRequest|null>(null);
  useEffect(()=>()=>upload.current?.abort(),[]);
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
    setZoom(1);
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
    upload.current=xhr;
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
    xhr.onabort=()=>setMessage("Upload cancelled. Server computation may already have started.");
    xhr.onloadend = () => setBusy(false);
    xhr.send(file);
  }
  return <section className="panel vision-workspace">
    <p>Benchmark domain · MVTec AD metal_nut. Rubber seal inspection is unvalidated.</p>
    <p>JPEG, PNG or WebP · up to 5 MiB and 4 million pixels. Anomaly scores are not defect probabilities.</p>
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
    {busy&&<button type="button" onClick={()=>upload.current?.abort()}>Cancel upload</button>}
    <p role="status">{message || result?.decision}</p>
    {busy && <progress aria-label="Upload progress" value={progress} max={1} />}
    {preview&&<div className="iot-actions">
      <label>Image zoom<select value={zoom} onChange={e=>setZoom(Number(e.target.value))}>
        {[1,2,3,4].map(value=><option key={value} value={value}>{value}×</option>)}</select></label>
      <button type="button" onClick={()=>{setZoom(1);setOpacity(.45);}}>Reset image view</button>
      <label><input type="checkbox" checked={showHeatmap} onChange={e=>setShowHeatmap(e.target.checked)}/> Show heatmap overlay</label>
      <label><input type="checkbox" checked={showMask} onChange={e=>setShowMask(e.target.checked)}/> Show binary mask</label>
    </div>}
    <div className="vision-images" style={{"--image-zoom":zoom} as React.CSSProperties}>
      {preview && <figure><figcaption>Original image</figcaption>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={preview} alt="Uploaded component" onLoad={e=>{
          const image=e.currentTarget;
          if(image.naturalWidth*image.naturalHeight>4000000){setFile(undefined);setResult(undefined);setMessage("Image exceeds 4 million pixels.");}
        }}/></figure>}
      {showHeatmap&&result?.heatmap && <figure><figcaption>Anomaly overlay</figcaption>
        <div className="vision-overlay">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={preview} alt="" />
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={result.heatmap} style={{opacity}} alt="Model anomaly heatmap" />
        </div><label>Overlay opacity <input type="range" min="0" max="1" step=".05"
          value={opacity} onChange={e => setOpacity(Number(e.target.value))} /></label></figure>}
      {showMask&&result?.mask && <figure><figcaption>Estimated anomaly regions</figcaption>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={result.mask} alt="Thresholded anomaly mask" /></figure>}
    </div>
    {result && <dl><dt>Anomaly score</dt><dd>{result.score.toPrecision(4)}</dd>
      <dt>Classification</dt><dd>{result.decision}</dd>
      <dt>Original dimensions</dt><dd>{result.dimensions.join(" × ")}</dd>
      <dt>Decision threshold</dt><dd>{result.threshold.toPrecision(4)}</dd>
      <dt>Inference latency</dt><dd>{result.latency_ms.toFixed(1)} ms</dd>
      <dt>Model version</dt><dd>{result.model_id} · {result.version.slice(0, 12)}</dd></dl>}
    {result?.heatmap_scale&&<section aria-label="Anomaly heatmap color scale"><h3>Heatmap color scale</h3>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="heatmap-legend" src={result.heatmap_scale.legend_png} alt="Inferno anomaly-score color scale"/>
      <p>{result.heatmap_scale.minimum.toPrecision(4)} — {result.heatmap_scale.maximum.toPrecision(4)} model anomaly score · {result.heatmap_scale.colormap}</p>
      <p>Normalization: {result.heatmap_scale.normalization}. Values below zero and above the display maximum are clipped. This scale is not a calibrated probability.</p>
      <p>Actual image score range: {result.heatmap_scale.data_minimum.toPrecision(4)} to {result.heatmap_scale.data_maximum.toPrecision(4)}. Frozen pixel threshold: {result.heatmap_scale.pixel_threshold.toPrecision(4)}.</p>
    </section>}
    <p>Heatmaps show relative anomaly intensity, not calibrated defect likelihood. Binary masks use the frozen pixel threshold. Localization quality is limited; bounding boxes and defect type classification are not inferred.</p>
  </section>;
}
