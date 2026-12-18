# Research data retention

Do not automatically delete user/workspace records or alter existing retention
settings during security experiments. Existing telemetry research retention is
configuration-bound; reports, audit records and backup retention require explicit
operator policy before deployment. Raw images, model artifacts and dataset
archives stay outside Git. Security experiment dumps remain ignored and contain
only isolated synthetic test accounts, not user production records.

Production policy must define legal basis, authorized access, expiration,
encrypted backup lifetime, deletion requests and audit preservation. This document
does not establish a new data collection purpose or claim regulatory compliance.
