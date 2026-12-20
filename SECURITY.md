# Security

Use [private vulnerability reporting](https://github.com/kamziksvk/tatry24-station-qc/security/advisories/new) for suspected security problems. Include the affected version, potential impact and the smallest synthetic input that reproduces the behaviour. Remove secrets, private logs and real station data.

The latest published release is the supported version. Use ordinary issues for measurement accuracy questions and unexpected screening outcomes.

The library processes values supplied by the caller. It has no provider integrations. Validate input sizes, station identity, provenance, units and the freshness of each reading before using results in a dashboard.
