import assert from "node:assert/strict";
import {test} from "node:test";
import React from "react";
import {renderToStaticMarkup} from "react-dom/server";
import {SensorChart} from "../components/sensor-chart";
import {FeatureImportance,ModelScores} from "../components/model-visualization";

test("sensor gaps do not join observed segments or invent missing values",()=>{
  const html=renderToStaticMarkup(<SensorChart label="Pressure" unit="bar" points={[
    {time:"2026-12-16T00:00:00Z",value:10},{time:"2026-12-16T00:00:01Z",value:null},
    {time:"2026-12-16T00:00:02Z",value:12}]}/>);
  assert.equal((html.match(/<polyline /g)??[]).length,2);
  assert.match(html,/1 missing/);
  assert.match(html,/Missing<\/td>/);
});
test("absent measurements remain unavailable",()=>{
  const html=renderToStaticMarkup(<SensorChart label="Pressure" unit="bar" points={[]}/>);
  assert.match(html,/No observed sensor measurements/);
  assert.doesNotMatch(html,/<svg/);
  assert.match(renderToStaticMarkup(<ModelScores/>),/Unavailable/);
});
test("recorded thresholds start at their effective timestamp and respect units",()=>{
  const html=renderToStaticMarkup(<SensorChart label="Pressure" unit="bar" points={[
    {time:"2026-12-16T00:00:00Z",value:100},{time:"2026-12-16T00:00:10Z",value:110}]}
    thresholds={[{created_at:"2026-12-16T00:00:05Z",lower_bound:90,upper_bound:145,unit:"bar",source_note:"Recorded fixture"},
      {created_at:"2026-12-16T00:00:07Z",lower_bound:10,upper_bound:20,unit:"degC",source_note:"Different unit"}]}/>);
  assert.match(html,/data-threshold-effective="2026-12-16T00:00:05Z" x1="310"/);
  assert.doesNotMatch(html,/Different unit/);
});
test("negative permutation importance keeps its sign and causal limitation",()=>{
  const html=renderToStaticMarkup(<FeatureImportance values={{pressure:-0.12}}/>);
  assert.match(html,/-0.1200/);
  assert.match(html,/does not establish causality/);
});
