# core.archive and slot recovery — CP3A on both slots

Continuation of [the first preflight](2026-12-11-preflight.md). Private device selector and paths omitted. These are observations, not a standing authorization to repeat an OTA or an installation.

## Stock recovery

The owner approved two passes of the same-build Google full OTA, not a manual slot change. Compared the [Google OTA](https://developers.google.com/android/ota#cheetah) and [Google factory image](https://developers.google.com/android/images#cheetah) to the published SHA-256 values before using either. The factory ZIP is rescue media; it was not flashed.

```sh
sha256sum --check - <<'SUMS'
f009104ac32219ebc7b4da5faf9cfa238789f343cc7f6165ba57edd4537a0b0b  cheetah-ota-cp3a.261005.002.a1-f009104a.zip.part
5b5b06adb6566e20b927e887f42222f7387d25d37a3257b5f4655bb905aacdb8  cheetah-cp3a.261005.002.a1-factory-5b5b06ad.zip.part
SUMS
```

```text
cheetah-ota-cp3a.261005.002.a1-f009104a.zip.part: OK
cheetah-cp3a.261005.002.a1-factory-5b5b06ad.zip.part: OK
```

Each stock recovery pass used `adb -s "$pixel" reboot sideload-auto-reboot`, the same transport in sideload mode and `adb -s "$pixel" sideload "$ota_file"`. Both finished with `Total xfer: 2.00x`. Checked after Android completed startup each time, not inferred from the transfer. Selected output:

```sh
adb -s "$pixel" shell 'for p in ro.product.device ro.build.id ro.boot.slot_suffix ro.bootloader gsm.version.baseband sys.boot_completed; do echo "$p=$(getprop "$p")"; done'
```

```text
ro.product.device=cheetah
ro.build.id=CP3A.261005.002.A1
ro.boot.slot_suffix=_b
ro.bootloader=cloudripper-17.0-15902555
gsm.version.baseband=g5300q-260604-260807-B-16036236,g5300q-260604-260807-B-16036236
sys.boot_completed=1

ro.product.device=cheetah
ro.build.id=CP3A.261005.002.A1
ro.boot.slot_suffix=_a
ro.bootloader=cloudripper-17.0-15902555
gsm.version.baseband=g5300q-260604-260807-B-16036236,g5300q-260604-260807-B-16036236
sys.boot_completed=1
```

In bootloader mode after the second pass:

```sh
fastboot -s "$pixel" getvar all 2>&1 | sed -E 's/^\(bootloader\) //' | grep -E '^(current-slot:|slot-(successful|unbootable):[ab]:|snapshot-update-status:)'
```

```text
current-slot:a
slot-successful:a:yes
slot-successful:b:yes
slot-unbootable:a:no
slot-unbootable:b:no
snapshot-update-status:none
```

## Signed release and preview

The laptop and a separate x86-64 Ubuntu host independently verified the same archive with the pins in `release.toml`. Selected output:

```sh
python3 audit.py --bundle "$archive"
# After extraction, inside the verified bundle:
bash install --verify-only
```

```text
Local tar matches the signed digest. Not extracted or executed.
==> Checking the files (bundle mode)
    SHA256SUMS signed by 20567593566EEEE2DD8864608632C8075EB94673
    bundle checksums match
    manifest.json: Omamobile 2026.11.24 (developer preview), its plan matches the descriptor
    root image matches the signed bundle
    kernel 7.3.0-rc6-omamobile-g00860bdedea4, its modules in the root image
==> The files check out (the phone was not contacted)
```

On the laptop, Ubuntu fastboot reported the correct transport with `Integrated Camera` rather than `fastboot`; the unmodified installer refused it. Google's Platform-Tools 37.0.3 reported the same target as `fastboot`. The manual `--dry-run` with the measured matching bootloader reached its plan, staged an 8.1G sparse image, and ended with `not confirmed; nothing was written`. Android A returned with `sys.boot_completed=1`. This is not a completed preview or a Linux boot. CP3A remains untested in the guided index. Repeat the preview on the installation host; verify recovery, storage guard and slot success independently.
