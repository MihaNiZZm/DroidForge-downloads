# App Presets (MVP)

App Presets describes an Android app, its source, dependencies, version, certificate and compatibility information where available. `apps list` displays all presets as JSON. `apps plan` works on a local manifest and optional device inventory. `apps build` is implemented for YouTube ReVanced and writes one APK to a new path on the PC. These commands do not connect to a phone or grant any Android permissions.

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
  --output /private/apps/youtube-revanced-20.40.45.apk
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

## Additional sources

`apps plan happ`, `apps plan breezy-weather`, `apps plan gcam`, and `apps plan google-photos` provide source discovery and permission-review guidance. Their manifest-driven acquisition and install planning are deferred until specific variants and trust pins are verified. Relevant sources are [Happ's publisher](https://www.happ.su/main), [Happ's official release assets](https://github.com/Happ-proxy/happ-android/releases/expanded_assets/4.13.0), [Breezy Weather installation documentation](https://github.com/breezy-weather/breezy-weather/blob/main/INSTALL.md), [its certificate corroboration](https://github.com/privacyguides/verified-apps/issues/652), [Pixel Camera support](https://support.google.com/pixelcamera/), and [Google Photos on Google Play](https://play.google.com/store/apps/details?id=com.google.android.apps.photos). GCam ports must be selected by maintainer, camera hardware and device compatibility. No arbitrary GCam APK is selected by this first release.
