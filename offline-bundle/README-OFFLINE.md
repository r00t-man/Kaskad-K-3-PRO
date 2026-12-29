# Kaskad K-3 PRO offline bundle

This bundle was assembled on `backup-remna` without running any installer,
deployment script, product command, or system/network configuration change.

The Kaskad K-3 PRO tree in `kaskad-pro-dev/` was created with `git archive` from
the fetched `origin/dev` ref of `kaskad-pro`; it is not copied from the current
working checkout. The recorded version is kept in `SOURCE-METADATA/`.

`bin/goinstall` is a wrapper for the local goInstaller. It sets local product
source paths, `GOINST_NO_NET=1`, `GOINST_NO_SELF_INSTALL=1`, and
`GOINST_REF_gokaskad=dev`. It is prepared for a later, explicit invocation; it
was not run during this build.

## What is local

- Kaskad PRO 3 source, AmneziaWG amd64/arm64 payloads and `awg-quick`.
- `assets/templates_catalog.json.gz` and a runtime copy.
- Local source snapshots for the available product repositories.
- Local goInstaller, Git bundles, manifests, and previously cached artifacts.

## Limitations

This is not a proof of fully offline installation. System packages, apt
repositories, CA certificates, DNS, Let's Encrypt, Xray releases, Docker
images, and external API/runtime dependencies may still require network access
unless separately cached. The static analysis in `SOURCE-METADATA/` and the
final report classify these dependencies.

No PAT, password, cookie, private key, VPN user configuration, or production
secret is intentionally included. Git bundles preserve repository history and
therefore require manual secret/licence review before publication.


## Update mirror and cores

- `update/<branch>/install.sh` — raw mirror of the product installer for `main`, `test`,
  `dev` and rollback `v2.13`. The product self-updates from these public files.
- `kaskad-pro-dev/bin/` — pinned AmneziaWG userspace cores for amd64 and arm64.
  `r00t-man/Kaskad-K-3-PRO` is public, so no GitHub token is required. Local disk cores still win.
- The pinned AmneziaWG kernel module (v3.1.20260906) and Xray 26.3.27 remain upstream
  public downloads; their archives are archived on 192.168.1.111 in the local source archive.
