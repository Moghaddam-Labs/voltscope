# Changelog

All notable changes to VoltScope are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- A diagram in the README showing how VoltScope fits together, with a line of code behind every arrow. Bezel Diagram draws it from `bezel-diagram.yml`, redraws it when that file changes, and leaves a comment on a pull request when it may be out of date.
- CI can now be started by hand from the Actions tab. The diagram workflow also uses this to check the pictures it commits.

### Fixed

- VoltScope can read bills again. It sent Claude a `temperature` setting that the model no longer accepts and that newer versions of the `anthropic` library have removed, so bills failed.

### Changed

- The `anthropic` library stays below version 3, so its next big update can't break bill reading without warning.
- New tests send a bill through the real `anthropic` library to a local stand-in for Anthropic, which refuses the same settings.

## [0.1.0] - 2026-11-04

First tagged release of VoltScope, the bill-intelligence module of VoltEdge. It reads UK commercial energy bills and checks the figures.

### Added

- **Extraction:** sends supplier bills (PDF, PNG, JPG, WEBP, GIF and iPhone HEIC/HEIF) to Claude and parses the reply into a fixed JSON schema, never guessing missing fields.
- **Multi-page bills:** pages photographed separately are combined into one bill in the review app, the API (`?merge=true`) and the CLI (one sub-folder per bill).
- **Validation engine:** deterministic checks for reconciliation, VAT, MPAN format, contract dates, estimated reads, duplicate charges, missing supply points, missing required fields and low-confidence fields.
- **Non-energy bill detection:** a `not_energy_bill` warning when a document has no electricity or gas signal, such as a water bill.
- **Review app:** a web UI to upload bills, review extracted fields and findings, and correct them.
- **Persistence and dashboard:** SQLite storage with a portfolio dashboard.
- **Intelligence layer:** an Insights tab with alerts, renewals, estimated reads, duplicate charges, high unit rates, spend summary, supplier comparison and portfolio statistics, with no LLM calls.
- **Exports:** JSON, Excel and CSV, sharing the same flattening code so the formats never diverge.
- **Authentication:** optional API keys via `VOLTSCOPE_API_KEYS` and an `X-API-Key` header.
- **CLI:** batch processing from `./bills` to `./out` with a summary report.
- **Deployment:** Dockerfile and a Render blueprint.
- **Tests:** a golden validator suite, anchored by a real, anonymised OVO bill and a water bill fixture.
- CI workflow, README banner and an executive summary PDF.

### Changed

- Licence switched to a proprietary licence.
- The project now uses the VoltScope name consistently.
- The API reports a single version number, taken from the package.

[Unreleased]: https://github.com/Moghaddam-Labs/voltscope/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Moghaddam-Labs/voltscope/releases/tag/v0.1.0
