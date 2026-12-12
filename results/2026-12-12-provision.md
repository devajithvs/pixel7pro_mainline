# core.trial — provision the signed Cheetah preview

Question: can the [first-boot desktop](2026-12-11-first-boot.md) load the matching Google firmware and return to USB SSH? Same release and kernel. The input is the [verified CP3A factory ZIP](2026-12-11-stock-recovery.md), not a second Android installation. No SIM. Fingerprint was kept off by owner decision. Commands below omit private paths and transport configuration. Output excerpts omit device identifiers and personal data.

## Recovery copies before firmware

The unprovisioned phone slept and dropped USB. After the owner woke it, used the release installer's transient sleep inhibitor. The first backup's SSH reads timed out and its partial copy was removed. The second run used the same host key pin and bound SSH directly to the installation host's isolated USB address. The release checked each read-only, unmounted partition by rereading it on the phone. A second private copy on another machine was read back with direct I/O; both manifests matched byte for byte.

```sh
bash tools/nv-backup "$B"
(cd "$B" && sha256sum --strict -c SHA256SUMS)
(cd "$COPY" && while read -r digest image; do
  test "$(dd if="$image" iflag=direct bs=1M status=none | sha256sum | cut -d' ' -f1)" = "$digest" || exit 1
  echo "Direct read: $image OK"
done < SHA256SUMS)
bash tools/nv-backup --check "$B"
```

```text
7 partitions, each verified against the phone; SHA256SUMS, partitions.txt, NV-BACKUP
Direct read: efs.img OK
Direct read: efs_backup.img OK
Direct read: modem_userdata.img OK
Direct read: persist.img OK
Direct read: modem_a.img OK
Direct read: modem_b.img OK
Direct read: devinfo.img OK
efs: SAME
efs_backup: SAME
modem_userdata: SAME
persist: SAME
modem_a: SAME
modem_b: SAME
devinfo: SAME
```

## Provision and restart

The installation host rechecked the Google digest before extraction. Used a private virtual environment with the release's hashed camera requirements (unicorn 2.1.4 and pyelftools 0.33), and tmpfs staging. The owner authorized one restart. The boot ID changed and the pinned SSH host key matched on the same physical USB port. The fingerprint vendor files are present, but the service was masked before provisioning and remained inactive after reboot.

```sh
bash tools/phone-provision --dry-run --first-install --work "$STAGE" --nv-backup "$B" "$FACTORY"
tools/phone-ssh 'systemctl mask omamobile-fp.service'
bash tools/phone-provision --first-install --work "$STAGE" --nv-backup "$B" "$FACTORY"
tools/phone-ssh 'systemctl stop omamobile-modem >/dev/null 2>&1; (sleep 1; reboot-to omamobile) >/dev/null 2>&1 &'
# After USB returned:
tools/phone-ssh 'journalctl -b -u omamobile-boot-success --no-pager -o cat | grep "slot b already marked successful"; systemctl is-enabled omamobile-fp'
```

```text
dry run: nothing was changed on the phone
pushed 15 files to /usr/lib/firmware/updates, verified
pushed 9 files to /usr/share/omamobile/sensors/registry, verified
pushed 244 files to /usr/lib/omamobile-vendor/gnss, verified
pushed 1338 files to /usr/lib/omamobile-vendor/modem, verified
pushed 149 files to /usr/lib/omamobile-fp, verified
pushed 5 files to /usr/lib/firmware/omamobile/camera, verified
pushed 1 files to /, verified
slot b already marked successful
masked
```

## core.network and core.rescue — interface recovery, not connectivity

The first post-provisioning smoke run found no wireless interface. The prior boot logged a Broadcom firmware crash and a Wi-Fi startup terminated by SIGTERM. The next boot respected the unfinished-start marker. After reviewing both boots, the owner authorized one attended `omamobile-wifi-start --retry`. The marker cleared. No AP credentials were supplied. USB SSH after one software restart is not a USB replug or bootloader round trip.

```sh
tools/phone-ssh 'omamobile-wifi-start --retry'
tools/phone-ssh 'nmcli -t -f DEVICE,TYPE,STATE device status | grep :wifi:'
bash tools/phone-smoke
```

```text
omamobile-wifi: up: wlP1p1s0
wlP1p1s0:wifi:disconnected
| boot (required) | ok | kernel 7.3.0-rc6-omamobile-g00860bdedea4, slot b, up 3704s |
| storage guard (required) | ok | 55 partitions; only userdata and slot b's boot images writable |
| root (required) | ok | ext4 on userdata, 215G free |
| kernel health (required) | ok | no oops or BUG; 0 WARN, 131 error lines in dmesg (127 known, 4 new) |
| USB gadget (required) | ok | bound to 11210000.usb |
| session (required) | ok | Hyprland and the Omarchy shell running |
| Wi-Fi | ok | wlP1p1s0 on brcmfmac, link down |
| Bluetooth | ok | hci0, powered true |
| sound cards | ok | googleaocsndcar |
| sensors | ok | Accelerometer AmbientLight Proximity |
| cameras | skip | no libcamera tools |
| systemd units | not ok | failed: omamobile-sitd.service systemd-suspend.service |
```

## hardware.radio and hardware.sleep — failures still open

```sh
tools/phone-ssh 'systemctl show omamobile-sitd -p ExecStartPre; journalctl -k -b -o cat | grep "cpif: change_modem_state:"; systemctl show systemd-suspend.service -p Result -p ExecMainStatus; for i in /sys/power/suspend_stats/{fail,last_failed_errno}; do echo "${i##*/}=$(cat "$i")"; done'
```

```text
ExecStartPre={ path=/usr/lib/omamobile-vendor/omamobile-modem-cp ; [command omitted]; ignore_errors=no ; start_time=[Fri 2026-12-11 23:38:47 GMT] ; stop_time=[Fri 2026-12-11 23:40:47 GMT] ; pid=1213 ; code=exited ; status=1 }
cpif: change_modem_state: s5300->state changed (OFFLINE -> BOOTING)
Result=exit-code
ExecMainStatus=1
fail=198
last_failed_errno=-16
```

The modem daemon ran, but the SIT service's 120-second wait for CP ONLINE failed before registration. A missing SIM is not established as the cause. No second start attempted. Suspend reported busy; the kernel also disabled IRQ 109 before the attended Wi-Fi retry. Causality unknown. The temporary sleep hold expired. No claim of working suspend or unattended availability.

Verdict: all seven file transfers verified, all six required smoke rows passed. Controller and sensor enumeration do not prove audio playback, pairing, camera capture or GPS. Next discriminators: check the physical controls, Wi-Fi association and USB recovery separately; investigate the modem's boot state and suspend refusal before relying on power management.
