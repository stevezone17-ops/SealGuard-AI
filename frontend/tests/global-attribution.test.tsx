import assert from "node:assert/strict";
import {test} from "node:test";
import {renderToStaticMarkup} from "react-dom/server";
import {GlobalAttributionPlots} from "../components/global-attribution-plots";
test("plots preserve actual signed fixture terms and expose accessible chart descriptions",()=>{
 const result={records:[{class:"1",features:[{feature:"torque",label:"Torque",unit:"Nm",value:10,contribution:-.5}]},{class:"1",features:[{feature:"torque",label:"Torque",unit:"Nm",value:11,contribution:.25}]}],global:{torque:.375}};
 const html=renderToStaticMarkup(<GlobalAttributionPlots result={result}/>);assert.match(html,/Beeswarm-style/);assert.match(html,/feature dependence scatter/);assert.match(html,/Torque/);assert.match(html,/0.375/);assert.match(html,/class 1/);assert.match(html,/not causal/);
});
