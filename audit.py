"""Verify the pinned Cheetah release metadata. No installer, device I/O or large downloads."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
from urllib.request import urlopen

PIN = tomllib.loads(Path(__file__).with_name('release.toml').read_text())
VERSION = PIN['version']
BASE = f'https://pkgs.omamobile.org/releases/cheetah/{VERSION}/'
TAR = f'omamobile-cheetah-{VERSION}.tar'
PARTS = ['boot_b', 'init_boot_b', 'vendor_boot_b', 'vendor_kernel_boot_b', 'dtbo_b', 'userdata']


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def fetch(name):
    with urlopen(BASE + name, timeout=12) as response:
        data = response.read(65537)
    require(len(data) <= 65536, f'{name}: exceeds metadata limit')
    return data


def verify_signature(directory, name):
    result = subprocess.run(
        ['gpgv', '--homedir', directory, '--keyring', str(directory / 'release.gpg'),
         '--status-fd', '1', name + '.sig', name],
        cwd=directory, capture_output=True, text=True,
    )
    require(result.returncode == 0, f'{name}: gpgv rejected signature: {result.stderr.strip()}')
    signatures = [line.split() for line in result.stdout.splitlines()
                  if line.startswith('[GNUPG:] VALIDSIG ')]
    require(len(signatures) == 1 and signatures[0][-1] == PIN['primary_key'],
            f'{name}: wrong signing key')


def audit():
    checksum = TAR + '.sha256'
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for name in ('omamobile.gpg', 'SHA256SUMS', 'SHA256SUMS.sig', checksum, checksum + '.sig'):
            (folder / name).write_bytes(fetch(name))
        # The mirror's .gpg file is ASCII armor containing package and release keys.
        # gpgv needs binary packets and must not accept a package-key signature.
        keys = (folder / 'omamobile.gpg').read_bytes()
        require(hashlib.sha256(keys).hexdigest() == PIN['keyring_sha256'], 'keyring changed')
        subprocess.run(['gpg', '--no-options', '--homedir', folder, '--batch', '--dearmor',
                        '--output', 'release.gpg', 'omamobile.gpg'], cwd=folder, check=True)
        verify_signature(folder, 'SHA256SUMS')
        verify_signature(folder, checksum)
        require((folder / checksum).read_text().split() == [PIN['tar_sha256'], TAR],
                'archive checksum differs from pin')
        sums = (folder / 'SHA256SUMS').read_text().splitlines()
    raw = fetch('manifest.json')
    digest = hashlib.sha256(raw).hexdigest()
    require(digest == PIN['manifest_sha256'] and any(
        line.split() == [digest, 'manifest.json'] for line in sums), 'manifest not pinned and signed')
    manifest = json.loads(raw)
    install = manifest['install']
    require(manifest['version'] == VERSION and manifest['device']['codename'] == 'cheetah'
            and install['product'] == 'cheetah', 'unexpected release or device')
    require(manifest['commits']['omarchy-mobile'] == PIN['omamobile'][:12]
            and manifest['kernel']['commit'] == PIN['linux'][:12], 'source pin mismatch')
    require(install['require_matching_bootloader_slots'] is True
            and install['require_unlocked_bootloader'] is True, 'missing bootloader requirement')
    require([w['partition'] for w in install['writes']] == PARTS
            and install['writes'][-1]['erases_userdata'] is True
            and install['storage_guard_allowlist'] == PARTS
            and install['after'] == ['set-active b', 'reboot'], 'write plan differs from review')
    print(f'cheetah {VERSION}: signed manifest and signed tar checksum match pins')
    print('Primary key:', PIN['primary_key'])
    print('Bundle source:', PIN['omamobile'])
    print('Kernel:', PIN['linux'])
    print('Declared writes:', ', '.join(PARTS), '(ERASES userdata); then select B and reboot')
    print('Requires unlocked device and matching slot bootloaders. No device checks performed.')


def host():
    tools = 'adb fastboot img2simg simg2img mke2fs debugfs e2fsck resize2fs zstd lz4 cpio openssl gpg gpgv unzip readelf fsck.erofs'
    missing = [tool for tool in tools.split() if not shutil.which(tool)]
    free = shutil.disk_usage('.').free / 10**9
    print('Missing host tools:', ', '.join(missing) or 'none')
    print(f'Workspace free: {free:.1f} GB (installer guidance: about 35 GB)')
    return 1 if missing or free < 35 else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument('--host', action='store_true', help='offline tool and disk check only')
    options.add_argument('--bundle', type=Path, help='also hash an existing local release tar')
    args = parser.parse_args()
    if args.host:
        return host()
    audit()
    if args.bundle:
        require(args.bundle.is_file(), 'expected a local archive file')
        with args.bundle.open('rb') as archive:
            require(hashlib.file_digest(archive, 'sha256').hexdigest() == PIN['tar_sha256'],
                    'local archive checksum mismatch')
        print('Local tar matches the signed digest. Not extracted or executed.')
    else:
        print('Metadata only. No archive or images downloaded or verified.')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f'STOP: {error}')
