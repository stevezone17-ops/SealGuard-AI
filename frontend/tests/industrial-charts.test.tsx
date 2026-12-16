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
test("negative permutation importance keeps its sign and causal limitation",()=>{
  const html=renderToStaticMarkup(<FeatureImportance values={{pressure:-0.12}}/>);
  assert.match(html,/-0.1200/);
  assert.match(html,/does not establish causality/);
});
