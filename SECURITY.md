# Security and privacy

Ray Nova is an experimental offline desktop game, not a hardened or security-audited application. The source currently has no application network service, telemetry or AI API calls. Installing dependencies or using GitHub workflows does require network access; optional TTS invokes locally installed programs found on PATH. Use trusted dependencies, PATH and assets. Treat unverified binaries as untrusted.

Player settings, initials and scores are local JSON in the per-user data directory (`RAY_NOVA_SAVE_PATH` can override it); never publish your save file or a log with private paths. See [Distribution](DISTRIBUTION.md). The application does not intentionally transmit these records.

For a suspected vulnerability or private-data leak use GitHub private vulnerability reporting if enabled. Otherwise open a minimal issue requesting a private contact channel without revealing exploit details or sensitive data. Ordinary defects belong in Issues. No supported security versions or patch SLA are promised; fixes are best effort. Do not disclose secrets in public reports.
