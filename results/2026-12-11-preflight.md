# core.host, core.identity — first-install preflight

Host-local Ubuntu utilities, extracted from the distribution packages without root. Run in the project directory. Tool presence and free space are a snapshot, not an archive or installation test.

```sh
export PATH="$PWD/.local/tools/usr/bin:$PWD/.local/tools/usr/sbin:$PATH"
python3 audit.py --host
```

```text
Missing host tools: none
Workspace free: 39.6 GB (installer guidance: about 35 GB)
```

Read-only identity checks, with the selected USB target in a private shell variable. Selected fields from a single attended Android → bootloader → Android round trip. Commands below omit the intervening owner-authorized transitions; they are not a script to run in sequence.

```sh
adb -s "$pixel" shell 'for p in ro.product.device ro.build.id ro.boot.slot_suffix ro.boot.flash.locked; do echo "$p=$(getprop "$p")"; done'
fastboot -s "$pixel" getvar all 2>&1 | sed -E 's/^\(bootloader\) //' | grep -E '^(current-slot:|product:|slot-(successful|unbootable):[ab]:|unlocked:|version-bootloader|version-baseband:)'
fastboot -s "$pixel" getvar version-bootloader:b
adb -s "$pixel" shell 'echo "Boot complete: $(getprop sys.boot_completed)"; echo "Running slot: $(getprop ro.boot.slot_suffix)"; echo "Running bootloader: $(getprop ro.bootloader)"'
```

```text
ro.product.device=cheetah
ro.build.id=CP3A.261005.002.A1
ro.boot.slot_suffix=_a
ro.boot.flash.locked=0
current-slot:a
product:cheetah
slot-successful:a:yes
slot-successful:b:yes
slot-unbootable:a:no
slot-unbootable:b:yes
unlocked:yes
version-baseband:g5300q-260604-260807-B-16036236
version-bootloader:cloudripper-17.0-15902555
getvar:version-bootloader:b                        FAILED (remote: 'variable (version-bootloader:b) not found')
Boot complete: 1
Running slot: _a
Running bootloader: cloudripper-17.0-15902555
```

The [signed factory list](https://pkgs.omamobile.org/releases/cheetah/2026.11.24/factory-builds.json) matches both running versions but marks CP3A `tested: false`. The guided install requires a tested pair. B's successful flag does not negate its unbootable flag or establish its bootloader version. No boot failure cause inferred. Fastboot `continue` returned to Android A. No install or slot change.

[Upstream slot policy](https://github.com/derekross/omamobile/blob/d9acfff7cb77aee92839ecf54cde3276bb42145b/CONTRIBUTING.md#31-stock-android-stays-on-slot-a): investigate the same-build Google full OTA path, not a forced slot switch or a downgrade. A [two-pass report for CP2A](https://github.com/derekross/omamobile/issues/1348) is not a CP3A result. The host already has a USB network on the release's default subnet; isolate the trial before SSH or provisioning.
