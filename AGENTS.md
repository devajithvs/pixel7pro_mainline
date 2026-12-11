# Pixel 7 Pro lab

Read `README.md`, then `gates.md`. Work one unblocked question at a time in table order unless the owner names another. `workflow.md` is the runbook. No second backlog or mandatory session diary.

- Default authority: host-only. A dedicated unlocked phone is not consent. Ask for the specific device session. No automatic discovery, reboot, slot switch, update, provisioning, install, wipe, flash, radio or secure storage operation. Never apply Nord commands, addresses, boot images, firmware or keys here.
- Stop on uncertain product, bootloader parity, recovery, charging safety, unexpected writes or a lost link. No bypasses, guessing slot state or accepting a prompt on the owner's behalf. Batch requests for physical attendance; do not loop on a failed boot.
- Reproduce the pinned release before forking. No cold build or large download without a disk/memory budget, explicit reason and go. Serialize hardware access and heavy jobs. Respect upstream licences, attribution and sign-off requirements. Contribute reusable fixes upstream; no third-party pushes.
- Change one thing. Record observed output, not expectations; include failures that change the next action. One reviewed Markdown record can serve many gates. Keep raw logs, IDs, images, keys, firmware, subscriber data, calibration and backups private outside Git. Never force-add ignored files. Inspect public evidence for leaks.
- Run `python3 check.py` before landing. Run `python3 audit.py` on a pin or verifier change. Do not promote results across different kernel/root/profile combinations without rerunning affected gates. Keep prior evidence and link its replacement. Commit small and publish only to the owner's project.
