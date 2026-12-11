# Dataset research

## UCI hydraulic condition monitoring

[Helwig, Pignanelli and Schütze via UCI](https://archive.ics.uci.edu/dataset/447/condition+monitoring+of+hydraulic+systems) document 2,205 real 60-second cycles from an experimental hydraulic rig with controlled component conditions. Signals include pressure, motor power, flow, temperatures, vibration and derived efficiency measures at different rates. Labels cover cooler efficiency, valve switching, internal pump leakage, accumulator pressure and a stability flag. CC BY 4.0 requires attribution.

Align by cycle, retain sampling rates, validate channel lengths and fit feature transforms on training groups. Compare raw and derived signals, since derived efficiency variables may encode target-related information. Group adjacent cycles or fault configurations to reduce leakage. One rig and constant load cycles limit transfer. Suitable for subsystem fault classification, with no direct evidence for seal degradation or remaining useful life.

## MVTec AD

[MVTec](https://www.mvtec.com/research-teaching/datasets/mvtec-ad) publishes over 5,000 real inspection images across 15 object and texture categories. Defect-free training images and normal and anomalous test images support anomaly scoring. Pixel masks support localization. The CC BY-NC-SA 4.0 license restricts commercial use and imposes attribution and ShareAlike conditions on sharing adaptations.

Standardize geometry with corresponding mask transformations and select thresholds on separate validation data. Keep official test images and masks out of model and threshold selection. Manufactured benchmark defects and controlled capture limit transfer. Suitable for a general inspection baseline. The benchmark does not establish O-ring defect performance.

## AI4I 2020

[UCI AI4I](https://archive.ics.uci.edu/dataset/601/ai4i) contains 10,000 synthetic manufacturing observations. The generator simulates product type, air and process temperatures, rotational speed, torque and tool wear. Targets are machine failure and component failure-mode indicators. CC BY 4.0 requires attribution.

Remove identifiers and failure-mode columns from predictors of aggregate failure. Fit encoding and scaling on training rows and test against contiguous blocks to reduce leakage from sequence structure. Compare simple rule and statistical baselines under class imbalance. It can exercise maintenance classification plumbing. Generator rules are a poor proxy for physical seal failures or field performance.

## Original O-ring images

The proposed dataset will contain original photos of healthy controls, confirmed defects and separately tagged lab examples. Size is undecided pending a pilot. Inputs include multiview calibrated photos and capture metadata. Targets include specimen condition, defect type, masks and review confidence. Preserve original resolution, separate specimens and lots before augmentation and audit background or capture shortcuts. Release rights depend on ownership and permissions. See the [collection protocol](DATA_COLLECTION_PROTOCOL.md).
