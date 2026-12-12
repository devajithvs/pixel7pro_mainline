# Cheetah — can the charge limit and private SSH return after a normal reboot?

Omamobile 2026.11.24 desktop, `7.3.0-rc6-omamobile-g00860bdedea4`, same [three tested modules](2026-12-12-charge-trial.md), USB connected. Recovered the radio first, changed the screen-off toggle independently, then tested the [persistent charge profile](../workflow.md#cheetah-20261124-charge-profile) across one attended reboot. No package or boot-image transaction. Observations below are selected, not raw logs.

## core.network and core.headless — screen off, network on

The previous boot's log showed a Wi-Fi firmware crash. The installed bring-up guard had withheld Wi-Fi. Used its documented, owner-approved retry once. The existing profile associated automatically. DNS and HTTPS worked but Tailscale was still at `NoState` following control connection failures; restarted the daemon without changing enrollment or SSH policy. Verified key-authenticated SSH from the laptop over Tailscale. USB SSH was intermittently rate limited during staging; the independent tailnet route remained usable.

```sh
omamobile-wifi-start --retry
nmcli -t -f DEVICE,TYPE,STATE device
getent ahostsv4 login.tailscale.com >/dev/null && echo DNS-ok
curl -LsS --max-time 8 -o /dev/null -w 'Tailscale HTTPS: %{http_code}\n' https://login.tailscale.com/
systemctl restart tailscaled
tailscale status --json | python3 -c 'import sys,json; j=json.load(sys.stdin); print(j["BackendState"],j["Self"]["Online"])'
iw phy phy0 wowlan show
```

```text
omamobile-wifi: up: wlp1s0
wlp1s0:wifi:connected
DNS-ok
Tailscale HTTPS: 200
Running True
command failed: Operation not supported (-95)
```

The PCI device's `power/wakeup` said enabled but `iw phy phy0 info` advertised no WoWLAN triggers. No `power/wakeup` control on the USB gadget controller. Do not rely on waking this kernel by network or USB. The previous USB session required a power-key wake. As the desktop user, switched off Omamobile's automatic suspend on secure screen lock. Stopped the temporary inhibitor. Before reboot, independent SSH sessions at uptimes 495 and 562 seconds showed `bl_power=4` and the same completed-suspend count (1).

```sh
omarchy-toggle omamobile-sleep off
# After reboot, in a fresh pinned SSH session over Tailscale:
if ! omarchy-toggle-enabled omamobile-sleep; then echo screen-off-suspend-disabled; fi
cat /sys/class/backlight/*/bl_power /sys/power/suspend_stats/success
systemctl --user is-active omamobile-sleepd.service
systemd-inhibit --list --no-pager | grep -c Attended-charger-test
timedatectl show -p NTPSynchronized
```

```text
screen-off-suspend-disabled
4
0
active
0
NTPSynchronized=yes
```

Wi-Fi came up automatically at boot, with DNS, HTTPS 200, Tailscale `Running True` and fresh connections over private SSH and USB. This is not a desktop-free boot, an AP-loss test, a USB-free reboot, a long soak or proof that the firmware crash cannot recur. Manual suspend is still possible. The modem service failed independently.

## core.power — persistent 50/45

`bash -n` and `systemd-analyze verify` passed. A pre-existing pending marker and already-loaded power modules each refused selection. Tested application and unmount in a private mount namespace first. Enabled both units without starting them live. The selector syncs a pending marker before the temporary mount. A failed selection or a reset before confirmation does not automatically retry the backport. The limit unit confirms the running build IDs, temperature guard, input limit, threshold readbacks, gauge alert, health and active SSH daemon before detaching the overlay and clearing the marker.

```sh
systemctl is-enabled cheetah-charge-{drivers,limit}.service
systemctl show -p ActiveState -p Result cheetah-charge-{drivers,limit}.service
journalctl -b -u cheetah-charge-limit -o cat --no-pager | grep -E 'restored:|note.gnu.build-id'
findmnt -rn -o FSTYPE -T /usr/lib/modules/$(uname -r)/kernel/drivers
test ! -f /etc/cheetah-charge/pending && echo marker-clear
cat /sys/class/power_supply/max77759-charger/{status,charge_control_end_threshold,charge_control_start_threshold}
cat /sys/class/power_supply/max170xx_battery/{capacity_alert_max,health,temp}
```

```text
enabled
enabled
ActiveState=active
Result=success
ActiveState=active
Result=success
/sys/module/max77759/notes/.note.gnu.build-id: OK
/sys/module/max17042_battery/notes/.note.gnu.build-id: OK
/sys/module/max77759_charger/notes/.note.gnu.build-id: OK
Charge limit restored: stop 50%, resume 45%, gauge alert 50%, temperature guard on
ext4
marker-clear
Not charging
50
45
50
Good
270
```

The kernel reported `charge stopped at 97 %`; USB stayed online and battery current measured −625 µA. All three packaged files retained their stock hashes. Slot B reported successful; kernel taint 0. Next discriminator: real 45–50% cycle under a normal server workload and replug, not a second threshold sweep. A mismatched kernel loses this ceiling; no automatic recovery from a hard hang was established.
