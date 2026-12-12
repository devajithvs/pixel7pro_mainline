# Trial and development loop

## 1. Spend kilobytes before gigabytes

Read `gates.md`. `python3 check.py` checks the queue and evidence links, **not** device readiness. An unblocked row is a question, not permission to skip an unmet prerequisite.

1. Run `python3 audit.py --host` on the intended work filesystem. If short, choose another work volume; do not prune another project's cache. Consult the [release host requirements](https://github.com/derekross/omamobile/blob/release-2026.11.24/docs/INSTALL.md#what-you-need) for packages. This check covers tool presence and free space, not versions or permissions.
   On Ubuntu with the shared libraries already installed, stage missing tools locally without sudo:
   ```sh
   mkdir -p .local/debs .local/tools
   (cd .local/debs && apt-get download android-sdk-libsparse-utils lz4 erofs-utils &&
     for deb in *.deb; do dpkg-deb -x "$deb" ../tools || exit 1; done)
   export PATH="$PWD/.local/tools/usr/bin:$PWD/.local/tools/usr/sbin:$PATH"
   ```
   Repeat the export in new shells. Check space again before extraction.
2. Run `python3 audit.py`. It verifies the signed checksum list and signed archive checksum with a temporary keyring, checks the primary fingerprint against `release.toml`, authenticates `manifest.json` and compares its source IDs and declared writes. Review the [pinned release notes](https://github.com/derekross/omamobile/releases/tag/release-2026.11.24) independently. No tag following, installer execution or phone contact. This does not inspect the installer code or authenticate a local tar.
3. Before any large transfer, ask for the Android build number and whether stock is on A. Record neither a serial nor account information. Compare the [release factory list](https://pkgs.omamobile.org/releases/cheetah/2026.11.24/factory-builds.json) and [Google factory image](https://developers.google.com/android/images#cheetah). If the build is absent or newer, resolve compatibility with the project; never guess, downgrade, or substitute a nearby build.
4. Only after disk and compatibility review, obtain the [release tar](https://pkgs.omamobile.org/releases/cheetah/2026.11.24/) and matching Google archive in private storage. Run `python3 audit.py --bundle "$BUNDLE"` before extraction; compare `sha256sum "$FACTORY"` with Google's published value. Do not mix a development installer, a release root and unrelated boot files. Retain the verified originals. Firmware is extracted locally, never published.

## 2. First device window — stop before writes

Ask once for the owner's availability, current OS, backup status and a data cable. Isolate the Pixel from the Nord and all other Android/fastboot devices. Only with permission for **read-only inventory**, on stock Android with USB debugging already authorized:

```sh
adb -d shell 'getprop ro.product.device; getprop ro.build.id; getprop ro.boot.slot_suffix; getprop ro.boot.flash.locked; getprop ro.bootloader'
```

Expect `cheetah`, exact build, `_a`, `0` and the running bootloader version. Empty, different, or multiple devices: stop. Do not publish raw USB output. This does **not** identify the other slot's bootloader. If already in bootloader mode, the owner can review the product, active slot, unlocked state and version locally; avoid bulk variable dumps.

- Stock A must be bootable. Require evidence for both slots' matching bootloaders, not merely two copies of the running version. [The guided installer can stop here](https://github.com/derekross/omamobile/blob/release-2026.11.24/docs/INSTALL.md#the-guided-install). If evidence is missing, stop and resolve with the maintainers. No reinstall flag, slot switch, bootloader write, forced match or AVB change to get past a refusal.
- Back up personal data, recovery codes and keys off-device and verify recovery. Confirm a tested cable, host tools, stock restore media, an attended button route and software return to fastboot. Stock A is **not** a data backup; returning may need a reset and may change radio state.
- With explicit permission, review the verified bundle's `bash install --dry-run` privately. It can ask for secrets. Compare every action against the audited write set, slot transition and expected reboots. Independently review UFS guard, slot success handling, boot-update hook, credential policy, provisioning and automatic fingerprint/secure storage effects. No unexplained operation is acceptable.

## 3. Separate, attended install decision

Installation destroys shared `userdata`. Present exact hashes, writes, expected loss, recovery plan and stop conditions for a fresh owner decision. Nothing here authorizes it. Follow the [matching release instructions](https://github.com/derekross/omamobile/blob/release-2026.11.24/docs/INSTALL.md) only within that decision. Prefer staged manual provisioning: after first Linux boot, **before** firmware provisioning or radio use, use the bundle's `tools/nv-backup`, verify checksums against the unit and a second private copy, including calibration and identity data. This later backup does not replace the pre-wipe personal backup. Do not enable fingerprint provisioning without separate secure-storage approval.

Prove Linux from kernel release, mounted root and guard readback; use the bundle's smoke tests as a starting point. Check actual SSH reachability from the host, not just `sshd` state. Keep the desktop intact for A/B comparison. If a link dies, stop, record the last observable event and return via the agreed recovery route. No unattended experiments until the relevant failure class has a proven return path. A userspace timer cannot prove recovery from a kernel hang.

## 4. Turn a phone trial into a server

- Capture the unmodified baseline first. Keep a reversible profile delta: package versions, unit enablement and overrides, update policy and rollback. Identify Omamobile's auto-sleep trigger before blanking the panel. Keep sleep off in server mode, not the thermal or charger protection. Prove a boot without compositor, login or unlock; a desktop session with the screen off is not enough.
- The release uses `172.16.42.1` over USB. If another device uses the same address, isolate its link with the owner's help **before first Linux boot**. Verify the USB path, route, host key and board identity before sending commands. Never repurpose a saved SSH alias or silently replace a known host key.
- Establish USB rescue independently before touching network policy. Default to key-only SSH with a pinned host key and private management paths. Any owner-approved password exception must match the specific non-root user and both tailnet source and destination; keep USB and root key-only. Check `sshd -t` and effective `sshd -T -C` rules before reloading. Validate from a second connection before closing the first. Keep secrets out of images. No exposed Docker socket, host-wide firewall reset or public port. Test the actual Compose bridge, DNS, NAT, mount and limits before changing Kconfig. Check `/proc/config.gz`, installed modules and userspace first.
- Record battery temperature, current, charge level, throttle counters and service latency at idle and under bounded load. Agree charge thresholds from device evidence, not Nord constants. Abort on unsafe temperatures, sensor loss or unexplained charging. Verify a real ceiling and hysteresis, not just a successful setter. Disable unreviewed boot writes including package hooks before updates; stage security updates with rollback and rerun affected gates.
- For Mali, inspect the render node, [PanVK package](https://github.com/derekross/omamobile/blob/release-2026.11.24/packages/mesa/README.md) and compute queues. For Tensor TPU, trace the GS201 kernel interface, firmware, memory mapping and native compiler/runtime separately; [Google's driver tree](https://android.googlesource.com/kernel/google-modules/edgetpu/) is a lead, not a Linux inference stack. Prove a small known-answer graph first. For each backend pin model, weights, quantization, inputs, runtime, CPU threads and accuracy tolerance. Record backend dispatch and fallback, CPU reference outputs, warm median end-to-end latency over identical runs, peak memory and thermals. A graphics demo, device node or CPU-only model cannot pass either gate.
- Keep cellular blocked until an Irish SIM is available. Record route and external connectivity before/during/after Wi-Fi loss without publishing subscriber IDs. A US carrier result is not portable. Keep a separate phone for emergencies.

## 5. Shortest change route

| What changed | Cheapest useful proof before promotion |
|---|---|
| Service or policy | One reversible override, restart only that service, test the effect from another host, revert. |
| Package | Build only the package, stage on the trial system and repeat the failing workload. |
| Driver module | Exact running config, symbols and ABI; build only the named module. No live unload of storage, power or the only access path. |
| Device tree | Build the board DTB/overlay only. Compare the resolved tree to the baseline and identify the actual delivery image. |
| Built-in or config | Isolated test worktree, fixed warm output directory and shared compiler cache. Freeze config, explain cache invalidations and build only affected targets. |
| Release | Reproduce from pinned source, toolchain, config and package inputs; compare hashes. Verify the whole image set and rollback together, then rerun the gates. |

Do not assume `fastboot boot` supplies Cheetah's DTB and ramdisks. See the [boot-chain notes](https://github.com/derekross/omamobile/blob/release-2026.11.24/device/cheetah/BRINGUP-M1.md). Require a demonstrated nonpersistent route for experimental code; otherwise remain offline and escalate. Never replace the known-good boot to test a hypothesis. Record time, cache reuse, bytes transferred and boots only when they help choose a route. Do not clone a kernel tree until a measured gap needs it.

Why this split: a prior port lost remote access when a new built-in driver image was installed before it had booted. Switching configurations in one output directory repeatedly invalidated warm builds. Whole-image rebuilds spent most of their time constructing filesystems, not testing the code. Keep the known-good boot, build cache and release packaging separate.

### Cheetah 2026.11.24 charge profile

Only after a [stock rollback and live trial](results/2026-12-12-charge-trial.md) of these exact files, with approval for persistence and an attended reboot. On the Pixel as root, from a private staging directory containing `charge-profile/` and the verified `backport/` artifacts, with no prior deployment:

```sh
install -d -m700 /etc/cheetah-charge
install -m755 charge-profile/charge /etc/cheetah-charge/
install -m600 backport/{max77759,max77759_charger,max17042_battery}.ko /etc/cheetah-charge/
install -m644 charge-profile/cheetah-charge-{drivers,limit}.service /etc/systemd/system/
systemd-analyze verify --man=no cheetah-charge-{drivers,limit}.service
systemctl enable cheetah-charge-{drivers,limit}.service
```

Do **not** use `--now`. After an approved normal reboot, verify both services, the running IDs, thresholds, gauge alert, current, guard and SSH as in the [persistence test](results/2026-12-12-server-power.md). `modinfo` reads the packaged files again after boot; it cannot identify running code. A mismatched kernel or incomplete boot leaves the next boot on packaged drivers **without a ceiling**. Inspect the journal and `/etc/cheetah-charge/pending`; do not clear a failure automatically. For rollback or before changing kernels, `systemctl disable cheetah-charge-{drivers,limit}.service` and reboot normally with approval. Do not unload drivers live. Requalify on a new release.

For remote access, `omarchy-toggle omamobile-sleep off` as the desktop user keeps automatic suspend separate from blanking and locking. `on` reverses it. This is not wake-on-LAN. A manual suspend can still require a physical wake.

## 6. One record per experiment, not per command

Use `results/YYYY-MM-DD-topic.md` with the gate IDs, question, pinned inputs/profile, one changed variable, a fenced `sh` command and a fenced `text` observation, verdict, limitations and next discriminator. Link it from the fourth column of `gates.md` as `[trial](results/YYYY-MM-DD-topic.md)`. Redact by allowlist before publication. Keep private raw captures in durable storage outside this repository. When correcting a result, keep its record and link the superseding one. No separate finding counter, index, changelog or duplicated status file.
