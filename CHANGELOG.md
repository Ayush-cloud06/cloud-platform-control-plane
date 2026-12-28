# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Workload boundary denies disabling, deleting or re-policying the telemetry KMS key, and deleting or changing the security alert topic.

## [1.0.0] - 2026-09-28

My first version (v0) was a prototype. Reviewing it before a real deployment showed me that it would have failed on `apply`, so I rebuilt it as a tested, documented module. **Breaking:** module layout, resource addresses and variables have all changed. v0 was never applied, so there is no state to migrate.

### Lessons from v0

- **Test the delivery path, not only the resource.** The trail bucket had no bucket policy for `cloudtrail.amazonaws.com`, so creating the trail would have failed with `InsufficientS3BucketPolicyException`.
- **Keep exports away from evidence.** The SIEM Firehose wrote to the CloudTrail evidence bucket, had no data source or S3 permissions, and its trust policy had a mistyped version (`"2012=10-17"`). It now has its own role and staging bucket.
- **Read what the API does, not what the name suggests.** `aws_servicequotas_service_quota` submits increase requests. Setting the VPC quota to 10 raised it from the default of 5 ([ADR 0004](docs/adr/0004-quota-monitoring-not-enforcement.md)).
- **Check who can assume a role.** The automation role trusted EC2, so any instance profile could use a PowerUser role and no CI system could.
- **Validate IAM prefixes.** The permission boundary listed `vpc:*`, which is not a service prefix; VPC actions live under `ec2:`.
- **Map to the current standard.** The mapping used ISO/IEC 27001:2013 numbering (e.g. A.12.4.1) and TISAX IDs that did not match the VDA ISA catalogue.
- **Document only what exists.** The README described files and features that were not there, such as `enterprise_strict.tfvars`, `provider.tf` and "tamper-proof" storage.

### Added

- `kms` module: rotating customer-managed key with a per-service, confused-deputy-safe key policy.
- `monitoring` module: 15 CIS AWS v3.0.0 section 4 metric filters and alarms.
- `guardrails` module: EBS encryption by default, IAM Access Analyzer, IAM password policy.
- `threat_detection` module: GuardDuty with severity-filtered EventBridge routing.
- `quota_monitoring` module: vCPU quota utilisation alarms, including GPU families.
- CloudTrail → CloudWatch Logs integration, S3 access logging, versioning, lifecycle and optional Object Lock.
- GitHub OIDC federation with audience and subject pinning, and wildcard rejection.
- Break-glass: MFA-age condition and an alarm on every use.
- Boundary denies for tampering with CloudTrail, GuardDuty, Config, alarms, log groups and evidence buckets.
- Input validation for emails, prefixes, retention values, OIDC subjects, boundary services and non-disableable alarms.
- `terraform test` suites (27 tests) running against a mocked AWS provider.
- CI: fmt, validate, TFLint, tests, Checkov with SARIF, gitleaks and docs drift, with SHA-pinned actions and Dependabot.
- `examples/minimal` and `examples/complete`.
- Documentation: compliance mapping (CIS / ISO 27001:2022 / NIST CSF 2.0 / VDA ISA), threat model, architecture, five ADRs and three runbooks.

### Changed

- Flattened `modules/core/*` into single-purpose modules composed by the root module.
- `features` is now a typed object with `optional(bool, false)` fields. Omitted flags no longer error, and all optional capabilities default to off.
- All resource names are derived from `name_prefix`, so multiple instances can coexist.
- SNS alerts support multiple recipients (`alert_emails`) and are KMS-encrypted with a scoped topic policy.
- Requires AWS provider 6.x.

### Removed

- The `aws_region` variable, which was unused. The caller's provider decides the region.
- The default alert email. An alarm nobody receives is not a control, so a recipient is now required.
