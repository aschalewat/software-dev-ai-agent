# Release readiness checklist (each item needs evidence or an explicit "N/A: reason")

**Requirements & scope:** all must-have requirements verified (qa report) · known limitations listed.
**Quality:** build green · mandatory tests executed with evidence · coverage ≥ threshold (measured) · no CRITICAL/unaccepted HIGH findings.
**Security:** secrets scan · dependency audit · threat-model actions closed · container scan (if applicable).
**Data:** migrations reviewed, tested on realistic data, rollback/compensation documented · backup verified.
**Operations:** health/readiness probes · logging/metrics/alerts · dashboards · runbooks · capacity check.
**Delivery:** versioned artifacts · reproducible build · pipeline green · config per environment · feature flags.
**Rollback:** documented, rehearsed or reviewed · data compatibility of previous version · decision owner named.
**Communication:** release notes · CHANGELOG · stakeholders informed.
**Approval:** G7 human approval recorded by a human via `scripts/sdlc gate approve`.
