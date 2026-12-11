# AI4I 2020 Predictive Maintenance Dataset

[S. Matzka via UCI](https://doi.org/10.24432/C5HS5C), CC BY 4.0. The data
are synthetic. Publication metadata calls the integer identifier UID, while
the CSV header is UDI. Product ID includes a quality code and serial number.
Both identifiers are excluded from predictors and UDI remains sample metadata.

Product type is L, M or H. Air and process temperature are in kelvin,
rotational speed in rpm, torque in newton-metres and tool wear in minutes.
Machine failure is the binary aggregate label. TWF, HDF, PWF, OSF and RNF
denote tool wear, heat dissipation, power, overstrain and random failure,
respectively. Exclude all five from predictors. Report discrepancies with
the aggregate without rewriting publisher labels.

The generator uses temperature random walks and accumulating tool wear.
Adjacent rows can share operating regimes. Results characterize this generator
and provide no direct evidence of field failure or seal prognosis.

Run `python -m ml.datasets.ai4i` for observed dimensions and a local manifest.

The acquired file contains 10,000 rows and 14 columns, with 339 machine
failures and 9,661 normal rows. The mode indicators and aggregate label
disagree on 27 rows. The 522,170-byte publisher ZIP has SHA-256
f601f14294bcf190f9d720676b7f0aea46a26cde9ab8ebc7b4f8174d9d26b252.
