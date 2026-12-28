# Security and recovery

## Trust and updates

The launcher retains upstream signed engine-manifest verification and
runtime hash checks. Upstream launcher self-replacement is disabled.
LarpingBeer does not operate its own signed update service. Review the source
and provenance of any locally imported package. Hashes supplied alongside an
untrusted file do not authenticate it.

The hosted artifact checksum manifest detects changes relative to the
manifest. Development executables are unsigned. Do not treat a successful
checksum as a publisher signature.

## User data

Configuration, saves and mods are user data. Back them up before changing
settings or importing packages. The inherited snapshot feature checks its
stored hash before restoration. Archive handling validates entries and stages
changes. System tools can request elevation. Review the requested operation
and decline it if unexpected.

## Recovery

If an operation fails, retain the error and inspect the relevant launcher
logs. Use a known-good configuration snapshot or save backup when appropriate.
Avoid overwriting the only copy of a save. The launcher stores its own data
under the LarpingBeer data directory by default. Report issues with a
redacted log and remove personal paths before sharing.

## Reporting

Report vulnerabilities privately to the repository maintainers where GitHub
private vulnerability reporting is available. Avoid attaching game files,
credentials or unredacted logs to public issues.
