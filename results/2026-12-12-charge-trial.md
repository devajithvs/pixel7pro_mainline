# core.power — does the charge inhibit work with USB still supplying power?

Attended Cheetah, provisioned desktop, Omamobile 2026.11.24, `7.3.0-rc6-omamobile-g00860bdedea4`. The only driver change was the [three pinned modules](2026-12-12-charge.md). The battery was already above target. This checks an immediate stop, hysteresis and restart, not a full cycle.

## Stock control and rollback

The release ramdisks had no power modules. Used a temporary systemd oneshot with `DefaultDependencies=no`, ordered before modules-load, udevd and udev-trigger. Before selecting drivers it removed its arm file and target link, synced the filesystem and required all three modules to be absent from sysfs. It verified the installed files and separately checked the three copies under tmpfs. The only mount was a read-only overlay on the kernel drivers directory with the tmpfs copies first, packaged drivers second. No module unload, package transaction, slot switch or boot image write.

First used exact installed copies. The initial USB event monitor timed out; a new pinned SSH session showed the new boot, not a failed boot. Observed disarm, mount and charger probe in order. A **second**, ordinary reboot returned to ext4 without the selector or tmpfs copies. All three running GNU build IDs and file hashes matched the original release. Only then used the same route with the candidate on the third boot. Selected output across boots:

```sh
journalctl -b -o short-monotonic -u cheetah-power-once.service --no-pager
journalctl -b -k -o short-monotonic --no-pager | grep 'temperature guard on'
d=/usr/lib/modules/$(uname -r)/kernel/drivers
findmnt -rn -o FSTYPE,OPTIONS -T "$d"
for m in max77759 max17042_battery max77759_charger; do
    sha256sum "$(modinfo -F filename "$m")"
    od -An -tx1 -j16 /sys/module/$m/notes/.note.gnu.build-id | tr -d ' \n'; echo
done
```

```text
[    2.847242] pixel7pro bash[577]: Single-use selector disarmed on disk
[    2.870302] pixel7pro bash[577]: Read-only driver overlay selected
[    4.592475] pixel7pro kernel: max77759-charger max77759-charger.2.auto: temperature guard on (max170xx_battery)
```

Rollback filesystem and running IDs:

```text
ext4 rw,relatime
21fc985023bc9092a586d691eac696efa838a23d
76d2f99abf917462f6aa8ee1080441c16773fd7d
671aea7cecf0ceecb2ccb65e8f8434cc7116e7cb
```

Candidate filesystem and running IDs, same order. File hashes matched the offline record. Kernel taint was zero and slot B already marked successful.

```text
overlay ro,relatime,lowerdir=/run/cheetah-power-once:/usr/lib/modules/7.3.0-rc6-omamobile-g00860bdedea4/kernel/drivers,redirect_dir=on
9eafc73e2e8d7465a77b7c3ba58c23b384087cdd
9085251e35d7666fbbe783df96e62b686bd703cc
34449daca7e45dec95c6df03dd4d53d24c797763
```

## Charger response

The charger started at 0/100, gauge alert 0, current +615000 µA, status Charging. Set start to 0 (automatic) then end to 50. Read back 45/50. The kernel reported a stop immediately; status lagged, then read Not charging, current −3750 µA. The guard remained on, input limit 500000 µA, health Good. A brief sweep around the actual 97% tested the latch without waiting for a full discharge. The supervised sweep restored the target on exit, checked temperature and health between steps and allowed the current to settle. Selected operations and samples:

```sh
c=/sys/class/power_supply/max77759-charger
b=/sys/class/power_supply/max170xx_battery
start=$c/charge_control_start_threshold; end=$c/charge_control_end_threshold
measure() {
    printf 'start=%s end=%s soc=%s alert=%s online=%s status=%s current_uA=%s temp_decic=%s\n' "$(cat "$start")" "$(cat "$end")" "$(cat "$b/capacity")" "$(cat "$b/capacity_alert_max")" "$(cat "$c/online")" "$(cat "$c/status")" "$(cat "$b/current_now")" "$(cat "$b/temp")"
}
echo 0 > "$start"; echo 50 > "$end"
# With the limit settled, 97% SOC, USB online, guard on and both supplies healthy:
measure
trap 'echo 50 > "$end"; echo 0 > "$start"' EXIT
echo 99 > "$end"; sleep 3; measure
echo 97 > "$start"; sleep 5; measure
echo 50 > "$end"; echo 0 > "$start"; trap - EXIT; sleep 5; measure
```

```text
start=45 end=50 soc=97 alert=50 online=1 status=Not charging current_uA=-1562 temp_decic=288
start=94 end=99 soc=97 alert=99 online=1 status=Not charging current_uA=-6875 temp_decic=288
start=97 end=99 soc=97 alert=99 online=1 status=Charging current_uA=657500 temp_decic=287
start=45 end=50 soc=97 alert=50 online=1 status=Not charging current_uA=-5625 temp_decic=288
```

**Verdict:** live inhibit, hold and resume demonstrated. At near-zero current the battery's status toggled with the sign (including +312 µA) while charger status stayed Not charging. Do not equate battery status alone with sustained charging. The ceiling does not actively drain a USB-powered phone. The original ext4 module hashes were rechecked underneath the candidate in a private mount namespace. Removed the staged files, unit and activation link; the read-only RAM overlay and 45/50 policy last only this boot. The sleep inhibitor was temporary. Next: measure a real 45–50% cycle, cable replug and wake at the rising limit before considering persistence. No sleep-wake or automatic hard-hang recovery claim.

## core.network and core.rescue — access boundary

The host's USB network profile matched the original physical port. The owner enabled the replacement port; fresh pinned USB SSH returned across the control, fallback and candidate boots. On the fallback boot USB also disappeared during s2idle and returned after an attended wake. This is not unattended rescue.

Wi-Fi was already absent and Tailscale offline **before** the driver trial. The packaged bring-up guard skipped Wi-Fi on reboot. No retry or radio change in this trial.

```sh
journalctl -b -1 -k -o cat --no-pager | grep -E 'FW failed to initialize|Firmware has halted or crashed'
journalctl -b -u omamobile-wifi.service -o cat --no-pager | grep 'Wi-Fi stays off'
```

```text
brcmfmac 0001:01:00.0: brcmf_pcie_download_fw_nvram: FW failed to initialize
ieee80211 phy270: brcmf_fw_crashed: Firmware has halted or crashed
omamobile-wifi: the last bring-up (2026-12-12T03:03:58+00:00) never finished; Wi-Fi stays off this boot.
```
