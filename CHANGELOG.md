# Changelog

## 0.1.5 — experimental baseline

- Detect cameras linked to the configured iCSee account when `camera_id` is blank.
- Increased HEVC probe limits and explicit input frame rate.
- Deterministic HLS segment naming and diagnostics for received HEVC bytes and playlist creation.
- HTTP directory server on port 8099.

## Repository packaging

- Added repository metadata, security guidance, troubleshooting notes and CI validation.
- Pinned the upstream `xmplayer` dependency to a specific Git commit for repeatable builds.
- Preserved the known-working 0.1.5 bridge behavior; no unverified P2P protocol changes were made.
