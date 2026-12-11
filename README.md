# Pixel 7 Pro · native Linux server

Run an always-reachable server on Google **cheetah** (GS201 / Tensor G2). Start with an unmodified, signed [Omamobile developer preview](https://github.com/derekross/omamobile/releases/tag/release-2026.11.24) and its Arch Linux ARM userspace. Keep the phone UI available for a trial. Then prove the same services without a logged-in desktop. This is a validation and driver project, **not an installer**.

**Start here** — Python 3.11+, Linux, GnuPG (`gpg` and `gpgv`). No phone or root needed.

```sh
python3 check.py          # next question and incomplete gates, offline
python3 audit.py --host   # tools and space on the current filesystem
python3 audit.py          # small signed metadata only; no image download
```

[Live gates](gates.md) · [Trial, safety stops and change routes](workflow.md) · [Release pins](release.toml)

## Why start here?

- The [Cheetah release](https://github.com/derekross/omamobile/releases/tag/release-2026.11.24) reports boot, UFS, USB networking, charging, Wi-Fi, Mali graphics and mobile data on one US network. It also reports sleep that USB and Wi-Fi cannot wake, update hooks that write boot images, no USB host mode, incomplete telephoto focus and no Bluetooth headset calls. **Do not rely on this phone for emergency calls.** These are community reports, not results from our unit.
- The [root package listing](https://pkgs.omamobile.org/releases/cheetah/2026.11.24/omamobile-rootfs-cheetah-2026.11.24-aarch64.MANIFEST) includes Docker, Compose and `vulkan-panfrost`. Compare the [kernel fragment](https://github.com/derekross/omamobile/blob/d9acfff7cb77aee92839ecf54cde3276bb42145b/kernel/configs/omamobile.config) and [arm64 defaults](https://github.com/derekross/linux-omamobile/blob/00860bdedea46569f43602dd24fd1ca00ecb8e96/arch/arm64/configs/defconfig) against the running config before rebuilding. Packages do not prove working containers or inference.
- This is a **mainline-based fork**, not unmodified upstream Linux. The [upstream Google board directory](https://github.com/torvalds/linux/tree/master/arch/arm64/boot/dts/exynos/google) and the [Pantah alternative inspected](https://github.com/pmOS-for-pantah/linux/blob/4921f4e466b39a37bc9fa308c1df60733ec2f053/arch/arm64/boot/dts/exynos/google/Makefile) are comparison points; `panther` is not `cheetah`. [Google's Pantah kernel](https://source.android.com/docs/setup/build/building-pixel-kernels) is a hardware reference, not the server target.

The first milestone is a useful, recoverable machine. Full server acceptance also requires **both** GPU and TPU inference, Docker Compose and Irish cellular failover. Full hardware support is a separate, longer goal. A blocked feature stays visible without holding up unrelated work. Any Nord migration is a separate decision after the trial.
