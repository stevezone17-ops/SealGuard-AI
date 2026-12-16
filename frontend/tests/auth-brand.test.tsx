import assert from "node:assert/strict";
import {test} from "node:test";
import {renderToStaticMarkup} from "react-dom/server";

import {AuthBrand} from "../components/auth-brand";
test("original hydraulic branding identifies illustration without invented measurements",()=>{const html=renderToStaticMarkup(<AuthBrand/>);assert.match(html,/Conceptual hydraulic circuit/);assert.match(html,/Illustrative schematic/);assert.match(html,/Industrial intelligence/);});

