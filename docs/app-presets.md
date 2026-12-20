# App Presets (MVP)

App Presets describes an Android app, its source, dependencies, version, certificate and compatibility information where available. `apps list` displays all presets as JSON. `apps plan` works on a local manifest and optional device inventory. `apps build` is implemented for YouTube ReVanced and writes one APK to a new path on the PC. These commands operate offline. Starting in 1.14, `apps devices` and `apps prepare` can read an explicitly selected USB device, and `apps apply` or `apps rollback` can execute a reviewed ReVanced or Happ transaction with its confirmation digest.

## YouTube ReVanced reference release

The first supported combination is YouTube 20.40.45 (versionCode 1557278144, Android 9+), ReVanced CLI 6.0.0, patches 6.2.1 and the ReVanced GmsCore user release 0.3.13.2.250932. The preset also recognizes the published 0.3.13.3.250932 user variant subject to matching the existing GmsCore signer. It is a prerelease, and its behavior with this preset still needs a device test. Prefer a version already validated with the device and patched app. GmsCore is a dependency installed separately and keeps its publisher's signature. The patched YouTube package is `app.revanced.android.youtube`.

Sources and provenance:

- [Google YouTube official listing](https://play.google.com/store/apps/details?id=com.google.android.youtube) and [the exact archived APK listing](https://www.apkmirror.com/apk/google-inc/youtube/youtube-20-40-45-release/youtube-20-40-45-2-android-apk-download/) which publishes the hash of the unmodified APK and earlier Google signing certificate. Both observed Android-version-dependent signing certificates are pinned.
- [ReVanced CLI 6.0.0 release asset hashes](https://github.com/ReVanced/revanced-cli/releases/expanded_assets/v6.0.0) and [CLI usage](https://github.com/ReVanced/revanced-cli/blob/main/docs/1_usage.md).
- [ReVanced official patches release](https://api.revanced.app/v5/patches), [public keys endpoint](https://api.revanced.app/v5/patches/keys) and [API schema](https://api.revanced.app/v5/openapi). The release metadata identifies patches 6.2.1 and links a detached signature. The exact RVP and signature hashes were observed in the local Mi 9T workspace, so authentication requires a trusted PGP key and a valid signature. ReVanced CLI 6.0 verifies provenance only for GitHub while these patches are built on GitLab. DroidForge verifies the exact staged bytes independently with GPG before passing the CLI's verification-bypass option. The JSON report records that the build attestation was unavailable. Patch version compatibility is left enabled.
- [GmsCore 0.3.13.2.250932 official asset hashes](https://github.com/ReVanced/GmsCore/releases/expanded_assets/v0.3.13.2.250932), [0.3.13.3.250932 official asset hashes](https://github.com/ReVanced/GmsCore/releases/expanded_assets/v0.3.13.3.250932) and [ReVanced documentation about GmsCore and updating](https://github.com/ReVanced/revanced-documentation/blob/main/docs/revanced-resources/questions.md).

The local original APK, CLI JAR and stable GmsCore files have been checked against the published hashes. They are deliberately supplied by the user. DroidForge does not distribute these binaries. The official PGP public key was retrieved and the local patches file's detached signature verified on the PC with primary fingerprint `A7835DFCACA14BDA3CD6EDD3633C6920FBE6A2FF`. The real manifest-driven `apps plan` passed input verification. A complete test build of YouTube ReVanced 20.40.45 with patches 6.2.1 also passed patching, APK signing and certificate verification on the PC. This isolated build used a disposable test key and was removed after verification. A build suitable for updating the user's existing installation still needs their signing key entry and password file.

## Local manifest

Use a directory outside any Git checkout for APKs, RVP, keys and passwords. Save the following JSON as `preset.json` there. Equivalent YAML manifests (`.yaml` or `.yml`) are supported with the optional `droidforge[yaml]` dependency. Paths are relative to the manifest. Each digest is required; replace the personal signing fingerprint and public keyring digest placeholders with the actual values. The pinned PGP fingerprint comes from the trusted official key (`patches_public_key` in the API's JSON response). Save its armored public key as `patches-key.asc`. Obtain the key through a trusted channel, confirm its full fingerprint and retain it between builds. Do not use the signature's claimed issuer alone as a trust anchor.

```json
{
  "schema_version": 1,
  "preset": "youtube-revanced",
  "gmscore_version": "0.3.13.2.250932",
  "patches_key_fingerprint": "A7835DFCACA14BDA3CD6EDD3633C6920FBE6A2FF",
  "user_signer_sha256": "EXISTING_YOUR_APK_SIGNER_CERTIFICATE_SHA256",
  "artifacts": {
    "youtube": {
      "path": "YouTube-20.40.45.apk",
      "sha256": "b7659da492a1ebd8bd7cea2909be4ee1f58e00a2586d65a1c91b2e1e5ec6acd1",
      "source": "https://www.apkmirror.com/apk/google-inc/youtube/youtube-20-40-45-release/youtube-20-40-45-2-android-apk-download/"
    },
    "cli": {
      "path": "revanced-cli-6.0.0-all.jar",
      "sha256": "c25549bc17d59d2eb94fa5f86e60e9b77a02772ca88f7050f8f1276f923a9958",
      "source": "https://github.com/ReVanced/revanced-cli/releases/expanded_assets/v6.0.0"
    },
    "patches": {
      "path": "patches-6.2.1.rvp",
      "sha256": "50f41e4656b7374a1c8fe5579fd107f697f86d7f13fc6cd194cf3821761dc4b4",
      "source": "https://api.revanced.app/v5/patches.rvp"
    },
    "patches_signature": {
      "path": "patches-6.2.1.rvp.asc",
      "sha256": "f47593cd5c25512dc57657ac2ca15f47cc23f0532ed80f442250c6074eb97472",
      "source": "https://api.revanced.app/v5/patches.rvp.asc"
    },
    "patches_keyring": {
      "path": "patches-key.asc",
      "sha256": "TRUSTED_PUBLIC_KEY_FILE_SHA256",
      "source": "https://api.revanced.app/v5/patches/keys"
    },
    "gmscore": {
      "path": "app.revanced.android.gms-250932004-signed.apk",
      "sha256": "62119f040d629a9cd3225f280649a464936730c6466cafb5b9dd5ded14269a65",
      "source": "https://github.com/ReVanced/GmsCore/releases/expanded_assets/v0.3.13.2.250932"
    }
  }
}
```

The reference preset is version-locked. To support a subsequent YouTube/patch combination, review its compatibility, published artifacts and signer before extending the preset. The command rejects unrecognized hash or source URL pins even if the private manifest is edited. Supply each source URL exactly as shown in the preset; the verified input report always uses these built-in public provenance links. It also checks the APK package, versionCode and certificate independently of the hash.

## Plan and local build

Requires JDK (Java and keytool), GnuPG and Android SDK build-tools (`aapt2`, `apksigner`). Android tools can be on PATH, under `ANDROID_HOME/build-tools`, or in the SDK already used by DroidForge Monitor. The APKs and tools are supplied locally. Existing ReVanced app updates require the existing private signing key and expected certificate fingerprint. For a first installation, generate and retain your own signing key separately. The MVP cannot rotate or silently create the persistent key.

To inspect the expected signing certificate from a previous locally built app, run `apksigner verify --print-certs /private/previous.apk` on the PC, recording only its certificate SHA-256 digest in the private manifest. Reuse the same keystore and entry alias. Password files must be private regular files (mode 0600 or stricter), outside Git. Provide the store password file and an optional separate entry password file. Supplying the key and password files directly to Android SDK signing avoids putting their values in command arguments.

```bash
droidforge apps list
droidforge apps plan youtube-revanced --manifest /private/apps/preset.json
droidforge apps build youtube-revanced \
  --manifest /private/apps/preset.json \
  --keystore /private/signing/revanced.keystore \
  --key-alias 'ReVanced Key' \
  --storepass-file /private/signing/storepass \
  --output /private/apps/youtube-revanced-20.40.45.apk \
  > /private/apps/revanced-build.json
```

The patching process uses a disposable keystore inside a private staging directory. DroidForge then signs with the persistent key via `apksigner`, validates the resulting package, version, permissions and exact expected signer, and publishes locally with an exclusive atomic link. Failed builds leave the old key and existing APKs untouched. Preparing a build requires enough free PC disk space for copied artifacts and temporary patching files.

## Device inventory and rollback

The `--installed` option to `plan` and `build` accepts a JSON file supplied by the user. This records the actual device SDK, supported ABI list, installed package versionCode and signing certificates. The following illustrates a device where both relevant packages have been confirmed absent.

```json
{
  "sdk": 35,
  "abis": ["arm64-v8a", "armeabi-v7a"],
  "packages_complete": false,
  "packages": {
    "app.revanced.android.gms": null,
    "app.revanced.android.youtube": null
  }
}
```

For an installed package replace `null` with an object containing `version_code` (integer) and `signers` (array of SHA-256 fingerprints). `packages_complete: true` means every package absent from the mapping was confirmed absent. Unknown installation state requires a fresh check and the planner does not infer a new installation from omission. The plan checks Android SDK and native ABI compatibility, signer continuity and versionCode. It reports `keep`, `install`, `update`, `reinstall_same_version`, `blocked`, or `check_installed_state` for each step, with GmsCore preceding YouTube.

Before manual installation preserve the exact previous APK(s), export settings and data where supported by each app, and verify signer continuity. A same-signer in-place update or same-version reinstall ordinarily retains app data, but back it up first. Downgrade may require uninstall and reinstall through Android followed by supported data import. Removing a first-time installation erases local app data. GmsCore stores account-related state and should never be removed just to work around a signature conflict. Sign in and test playback only after reviewing the dependency and app permissions. A built ZIP/APK manifest and certificate check do not prove device-level runtime compatibility.

## Confirmed USB transactions (1.14)

This workflow requires a POSIX host with private file permissions (tested on Linux), ADB over USB, Android 10 or later, Android SDK build-tools and the verified local APKs. The USB workflow has been tested on the PC with simulated Android package operations. Physical device installation and rollback have yet to be verified. Select a phone with USB debugging authorized and Android user 0 as its only user. Devices with secondary users or work profiles, system packages, and ambiguous retained-data package states are rejected because Android shares installed package binaries across users.

```bash
droidforge apps devices
droidforge apps prepare youtube-revanced \
  --manifest /private/apps/preset.json \
  --build-report /private/apps/revanced-build.json \
  --apk /private/apps/youtube-revanced-20.40.45.apk \
  --transport 5 \
  --output /private/apps/transaction-01
```

Replace `5` with the USB transport ID shown for the intended phone. `apps devices` shows the model, transport ID, USB port and connection status; device serials stay on the PC. `prepare` reads the installed packages and writes a new private transaction directory under an existing parent outside Git. It checks the original artifacts, PGP signature and the built APK's package, version and signer. It stages the pinned GmsCore APK and the user-signed YouTube APK, reads their SDK requirements and permissions, and checks their signatures against the selected device's Android SDK. The local `apps build` JSON report is required for YouTube and its APK digest and artifact pins must exactly match the supplied build and manifest. This is a local build record; cryptographic attestation of build derivation remains unavailable.

The resulting `plan.json` includes the selected USB model and port, hashed USB serial and Android ID, Android build fingerprint, SDK and ABI list, package steps in dependency order, previous and target APK metadata, SHA-256 hashes, permission review data, rollback behavior and the `plan_digest` confirmation value. Its `ready` status means the plan passed the compatibility checks. A signer conflict, known downgrade or incompatible Android SDK/ABI produces a `blocked` plan. Both preparation and inspection are read-only on the phone.

- `candidate/<package>/base.apk` contains the exact APK intended for installation.
- `before/<package>/` holds the verified previous base APK and every installed split, or is empty for a confirmed absent package.
- `journal.json` captures attempts, command results and verification outcomes on apply and rollback. Preserve it together with the plan and APKs for retries and rollback.

Transaction files contain private software and device inventory. Keep the whole directory outside version control under your private account. The prepared APKs and plan are read-only on the PC. Preparation captures APK files only. Export settings, account-related state and other app data separately before applying.

After reviewing `plan.json`, pass the actual 64-character `plan_digest` shown by `prepare`:

```bash
droidforge apps apply /private/apps/transaction-01 \
  --transport 5 --confirm PLAN_DIGEST
```

Apply checks the confirmed plan, candidate hashes and APK metadata, saved APK hashes, USB identity and current installed package state. It keeps an already exact install, installs GmsCore first, then YouTube, and verifies the signed installed APKs and SHA-256 hashes after each operation. Same-signer updates and reinstalls use replacement mode. First installations prohibit replacement. No Android runtime permissions are automatically granted. The PC serializes operations for the same private transaction directory and physical USB device. External app stores and other independent ADB clients can still change packages, so keep them idle during execution. [Android ADB package manager options](https://developer.android.com/tools/adb)

Each package operation records staging in the journal. Immediately before Android receives an install commit or uninstall request, DroidForge durably records the mutation and, for installations, its session ID. It records confirmed Android completion separately from subsequent APK verification. If the second package fails, the first may already have changed. Once a deterministic failure is fixed, repeat `apply` using the original digest. It verifies successful steps, retries only a deterministically failed operation whose original APK state remains exact, and reconciles a confirmed terminal result when post-operation verification failed. The USB transport ID can change after reconnection; use `apps devices` again and supply the new transport ID. A changed device identity, Android build or unrelated installed package state requires a fresh plan once no earlier mutation remains pending.

To undo a transaction, including a partially applied one, review the same plan's rollback actions and explicitly run:

```bash
droidforge apps rollback /private/apps/transaction-01 \
  --transport 5 --confirm PLAN_DIGEST
```

Rollback checks the full current state, follows the applied steps in reverse dependency order, and skips packages that were kept or remain in their original state. It removes first-time installs, which also removes local data created for those packages. For previous installations it attempts to restore the complete base and split APK set with the same signer and preserves the existing package through an in-place replacement. Production Android often rejects a versionCode downgrade. A refused restore stops rollback, retains the saved APKs and reports their location for manual recovery. A successful APK restoration does not establish that the older app can read any data changed by the update. [Android package manager shell commands](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/services/core/java/com/android/server/pm/PackageManagerShellCommand.java)

Rollback can be retried after a deterministic failure with the same confirmation, and it verifies the restored APK hashes or confirmed absence. Once rollback has started, create a new prepare transaction to install again. Physical sign-in, playback, permissions and app-data compatibility still need device tests.

### Unresolved Android operations

Android may process an install commit or uninstall after the host loses its connection. If Android's terminal result is missing, a pending marker remains under the PC's private DroidForge state directory and blocks further mutations and new transactions on that Android installation. A process interruption at the mutation boundary triggers the same conservative behavior. Observing the previous or intended APK hashes alone cannot establish that the earlier request has finished.

```bash
droidforge apps status /private/apps/transaction-01
```

`status` reads the saved journal and pending marker on the PC, including a recorded install session ID if available. It also reports the marker's exact location. When the journal durably records a terminal result and only marker cleanup was interrupted, repeating `apply` or `rollback` with the same confirmed plan can recover automatically. For an unresolved commit or uninstall, obtain independent evidence from the Android package installer or device administrator that the specific operation has reached a terminal state. If the result cannot be established, leave the marker in place and preserve the transaction and its APKs. DroidForge has no reliable generic terminal outcome probe for a lost installer response. After independently establishing the terminal result, archive the marker alongside the old transaction while all DroidForge operations are stopped, then make any required manual recovery and prepare a new transaction from the current device state. Keep the unresolved old journal as evidence; it remains ineligible for automatic apply or rollback.

### Direct Happ APK

Happ 4.13.0 for `su.happ.proxyutility` has a pinned package, versionCode 1773, publisher signing certificate and APK SHA-256 from its official GitHub release. This direct preset uses the same USB transaction and rollback checks, with a single package step. The alternate `com.happproxy` package is independent and its settings and local data remain outside the transaction.

```bash
droidforge apps plan happ
droidforge apps prepare happ \
  --apk /private/apps/happ-4.13.0.apk \
  --transport 5 \
  --output /private/apps/happ-transaction-01
```

The `plan` command reports `needs_pinned_apk`; supply the exact official release APK to `prepare`. Apply, status and rollback use the same commands and the Happ plan digest as above. Review VPN-service access and traffic routing, and enter subscriptions yourself. [Happ release assets](https://github.com/Happ-proxy/happ-android/releases/expanded_assets/4.13.0)

## Additional sources

`apps plan breezy-weather`, `apps plan gcam`, and `apps plan google-photos` provide source discovery and permission-review guidance. Their manifest-driven acquisition and install transactions are deferred until specific variants and trust pins are verified. Relevant sources are [Breezy Weather installation documentation](https://github.com/breezy-weather/breezy-weather/blob/main/INSTALL.md), [its certificate corroboration](https://github.com/privacyguides/verified-apps/issues/652), [Pixel Camera support](https://support.google.com/pixelcamera/), and [Google Photos on Google Play](https://play.google.com/store/apps/details?id=com.google.android.apps.photos). GCam ports must be selected by maintainer, camera hardware and device compatibility.
