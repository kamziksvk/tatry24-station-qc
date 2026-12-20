# Contributing to Tatry24 Station QC

The primary maintainer is [@kamziksvk](https://github.com/kamziksvk). English and Slovak reports are welcome.

## Reproduce a problem

Open a [public issue](https://github.com/kamziksvk/tatry24-station-qc/issues/new) with the Python version, expected result and a small synthetic example. For a clock problem give the batch time in UTC, reporting cadence and at least three invented station IDs. For a rejected measurement give the field, unit, elevation and averaging period. Leave private logs, real feeds and access keys out of reports.

## Propose a change

1. Fork the repository, create a branch and use a Python 3.11+ virtual environment.
2. Run `python -m pip install -e ".[test]"` and reproduce the problem in a test.
3. Keep the module usable offline. Document changes to thresholds, units and return values.
4. Run `python -m pytest -q`. Describe the observed behaviour before and after the change in your pull request.

Contributions are accepted under GPL-3.0-only. Submit only material you can share under those terms.

## Release process

The maintainer reviews changes and regression cases, checks CI across supported Python versions, verifies the distribution contents and runs a secret scan before tagging a release. Record behavioural changes and known limitations in the release notes.
