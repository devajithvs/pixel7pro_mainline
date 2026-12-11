# Omamobile 2026.11.24 first boot

Question: does the pinned developer preview boot on this CP3A Cheetah, with its expected storage policy and a successful slot mark? The [stock recovery evidence](2026-12-11-stock-recovery.md) covers the independent bootloader observations, matching factory archive and release verification. This is the desktop profile, before firmware provisioning. No SIM.

## core.host and core.recovery — installation boundary

Moved the trial to a separate x86-64 Ubuntu host after the laptop logged SSD write timeouts. Direct USB, isolated Google Platform-Tools 37.0.3, the verified bundle, and private staging on tmpfs. The owner supplied the confirmation for the no-write preview and a separate wipe confirmation after review of all six staged SHA-256 values. These observations are not authorization for another install. Private selectors, paths, account details and personalized image hashes omitted.

```sh
python3 audit.py --host
# In the verified release directory, with distinct private workspaces:
bash install --dry-run --work "$preview" --serial "$pixel" --bootloader-slots-match cloudripper-17.0-15902555
bash install --work "$stage" --serial "$pixel" --bootloader-slots-match cloudripper-17.0-15902555
```

Selected output (fastboot timing columns omitted):

```text
Missing host tools: none
Workspace free: 328.7 GB (installer guidance: about 35 GB)
==> Dry run done: nothing was written to the phone
Writing 'boot_b' OKAY
Writing 'init_boot_b' OKAY
Writing 'vendor_boot_b' OKAY
Writing 'vendor_kernel_boot_b' OKAY
Writing 'dtbo_b' OKAY
Sending sparse 'userdata' 34/34 (197736 KB) OKAY
Writing 'userdata' OKAY
Setting current slot to 'b' OKAY
Rebooting OKAY
```

## core.trial and core.rescue — first boot and USB access

The owner saw the PIN screen. The USB network device disappeared and returned during first-boot setup. A temporary networkd profile on the installation host matched the physical USB path, interface and `cdc_ncm` driver; no gateway. Verified the route over that interface, pinned the new host key from that link in a separate known-hosts file and used the release SSH helper through the installation host. No private login key copied to that host.

```sh
tools/phone-ssh 'tr -d "\0" < /proc/device-tree/model; echo; uname -r; findmnt -no SOURCE,FSTYPE,OPTIONS / | cut -d, -f1; grep -E "^androidboot.slot_suffix " /proc/bootconfig; grep -E "^(NAME|ID)=" /etc/os-release; systemctl is-system-running; df -h / | tail -1'
tools/phone-ssh 'journalctl -b -u omamobile-boot-success.service --no-pager -o cat | grep "slot b marked successful"; grep -E "^(AUTO_WRITE|SLOT)=" /etc/omamobile/boot-update.conf; systemctl --failed --no-legend --plain --no-pager | cut -d" " -f1'
```

```text
Google Pixel 7 Pro
7.3.0-rc6-omamobile-g00860bdedea4
/dev/sda31 ext4 rw
androidboot.slot_suffix = "_b"
NAME="Omarchy"
ID=omarchy
degraded
/dev/sda31      226G  8.1G  215G   4% /
slot b marked successful
AUTO_WRITE=yes
omamobile-aoc.service
omamobile-bt-addr@hci0.service
```

Read back block flags, not just mount options. As in this release's `tools/phone-smoke`, the installed Pixel policy applies to named partitions; it is not the RAM-only policy that also requires read-only whole disks.

```sh
tools/phone-ssh 'for disk in /sys/block/sd*; do printf "%s: " "${disk##*/}"; cat "$disk/ro"; done; for p in /sys/block/sd*/sd*; do if [ "$(cat "$p/ro")" = 0 ]; then grep -E "^(DEVNAME|PARTNAME)=" "$p/uevent"; fi; done'
```

```text
sda: 0
sdb: 1
sdc: 1
sdd: 1
DEVNAME=sda20
PARTNAME=boot_b
DEVNAME=sda21
PARTNAME=init_boot_b
DEVNAME=sda22
PARTNAME=vendor_boot_b
DEVNAME=sda23
PARTNAME=vendor_kernel_boot_b
DEVNAME=sda24
PARTNAME=dtbo_b
DEVNAME=sda31
PARTNAME=userdata
```

Verdict: Linux boot, expected kernel, ext4 root, partition allowlist and boot-success service mark observed. The USB session proves neither recovery after a reboot nor unattended headless operation. No package updates, firmware provisioning, fingerprint enrollment or radio activation requested. Next: with separate approval, verify the seven-partition NV backup and a second private copy before provisioning. Review automatic boot writes before any upgrade. Retest the two failed services after provisioning; their causes are not established by this capture.
