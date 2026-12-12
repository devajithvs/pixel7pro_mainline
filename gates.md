# What works here?

One row per decision. `open` = not proven, `blocked` = named dependency, `fail` = measured miss, `pass` = reviewed local evidence. No upstream claim is a local pass. `core` is the useful trial; `server` adds all workloads; `hardware` adds phone parity. Each milestone includes the preceding ones. Rows describe completion, not authority to run a test.

| Gate | State | Observable acceptance | Evidence or blocker |
|---|---|---|---|
| core.release | pass | Authenticate the manifest, source pins, write set and signed tar digest without downloading images. | [Metadata only](results/2026-12-11-release.md) |
| core.identity | pass | Confirm current OS, build number and access. With permission, identify cheetah, unlock state and active slot; check factory build compatibility. | [Identified, not cleared for install](results/2026-12-11-preflight.md) |
| core.host | pass | Installer tools and working space on the intended filesystem. | [Direct USB and RAM staging on the installation host](results/2026-12-11-first-boot.md) |
| core.archive | pass | Verify local tar against signed digest and exact factory archive against Google before extraction. | [Signed bundle and Google rescue ZIP](results/2026-12-11-stock-recovery.md) |
| core.recovery | pass | Stock A proven bootable, both bootloader versions independently known and equal, backups checked, return to fastboot demonstrated. Review dry-run against manifest with owner. | [Reviewed dry run and linked stock recovery evidence](results/2026-12-11-first-boot.md). Dedicated device, no stock data to retain. |
| core.trial | open | Attended, explicitly approved release trial: exact kernel, root, storage guard and successful slot state observed; off-device NV backup verified before provisioning. Compare desktop boot and phone controls. | [NV copies, firmware and desktop smoke](results/2026-12-12-provision.md). Physical controls outstanding. |
| core.rescue | open | Key-only USB SSH answers with Wi-Fi absent, after replug and after reboot; prove rescue to bootloader and back. | [First reboot](results/2026-12-12-provision.md); [USB returned without Wi-Fi but s2idle needed a wake](results/2026-12-12-charge-trial.md). Bootloader round trip untested. |
| core.power | open | Confirm gauge and current sign; measure charge stop and resume at agreed thresholds, including reboot and replug. Verify temperature protection, CPU scaling and bounded load without defeating limits. | [Build](results/2026-12-12-charge.md), [stop and resume](results/2026-12-12-charge-trial.md), [50/45 restored at boot](results/2026-12-12-server-power.md). Real cycle and replug unverified. |
| core.network | open | Wi-Fi, DNS, clock sync and authenticated SSH over Tailscale recover after AP loss and reboot with USB disconnected. USB rescue remains independent. No public SSH. | [Initial private SSH](results/2026-12-12-network.md); [firmware crash](results/2026-12-12-charge-trial.md); [Wi-Fi and Tailscale recovered across reboot](results/2026-12-12-server-power.md). AP loss and USB-free boot untested. |
| core.headless | open | Cold start without desktop login. Panel off, no automatic suspend. Three plain reboots recover SSH and a persisted checksum without input. Verify logs, disk and inode headroom. | [Screen-off SSH and automatic suspend disabled](results/2026-12-12-server-power.md). Desktop still enabled. |
| core.soak | open | 24 h plugged in with periodic remote health probes, battery and thermal samples, no unexplained outages or unbounded logs. Distinguish reboot, panic, hard hang and external power return; document tested self-recovery for each before unattended use. | |
| server.compose | open | Pinned ARM64 Compose service: bridge DNS and egress, memory limit, persistent volume and restart after reboot. Verify allowed access and denied public access from separate peers. | |
| server.gpu | open | Real inference dispatched to Mali, correct against CPU and faster end to end under the same test. | |
| server.tpu | open | Real inference dispatched independently to the integrated Tensor TPU, correct and faster than CPU. No GPU or CPU fallback. | |
| server.cellular | blocked | On an Irish network, remove Wi-Fi, observe data route and tailnet reconnect, restore Wi-Fi and verify failback. Repeat after reboot. | No SIM available. |
| server.soak | open | Repeat core soak under Compose and inference load, including cellular transition. Verify workload recovery, output and power envelope. | |
| hardware.usb | open | USB host storage I/O and safe role swap back to gadget; verify Type-C power negotiation and replug. | |
| hardware.display | open | Physical panel, brightness, refresh modes, blank/wake and accelerated rendering; compare actual frames and sustained pacing. | |
| hardware.input | open | Multitouch corners and gestures, physical keys, haptic feedback and torch observed. | |
| hardware.audio | open | Playback and recording on each path, protected speakers and call routing; no uncalibrated amp tests. | |
| hardware.bluetooth | open | Pair, reconnect, BLE traffic, A2DP media and two-way HFP call audio. | |
| hardware.radio | blocked | Mobile data, calls with two-way audio and SMS both ways, carrier provisioning, recovery and roaming limits documented. No emergency test calls. | [Modem did not reach ONLINE](results/2026-12-12-provision.md). Carrier tests also require SIM and owner-approved peer. |
| hardware.location | open | Cold GNSS fix and movement, light, proximity, motion, compass and other inventoried sensors respond to known stimuli. | |
| hardware.camera | open | Each physical camera captures and streams; verify focus, exposure, orientation, switching and repeatability. Include telephoto. | |
| hardware.media | open | Hardware encode/decode by supported codec with engine activity and decoded reference comparison. | |
| hardware.nfc | open | Read and write a test tag. Check UWB ranging separately with a known peer. | |
| hardware.security | open | Catalogue secure-element and TEE dependencies. With separate consent prove fingerprint enrol, accept, reject and delete without exposing templates. | |
| hardware.sleep | open | In the phone profile only, measure suspend draw, wake sources, resume and device recovery. Test shutdown, cable power and wireless charging separately. | [Suspend busy, IRQ disabled](results/2026-12-12-provision.md); cause not established. |
| hardware.coverage | open | Reconcile every stock SKU capability against the table. Split partial rows, add missing functions, identify drivers, firmware, userspace dependencies and mainline status per subsystem. No blanket parity claim with gaps. | |
