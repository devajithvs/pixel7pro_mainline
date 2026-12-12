"""Read-only modpost input for the pinned Cheetah module build, not a loader.

Run via the pinned USB shell: tools/phone-ssh 'python3 -' < charge_exports.py
Redirect stdout to stock/vmlinux.symvers on the build host. The release has no
Module.symvers or symbol CRCs. Use its installed arm64 Image for the namespace
and GPL flags and check every name against the running kernel. No addresses
leave the phone. See include/linux/export-internal.h and module_symbol.h.
"""

import gzip
import mmap
import os
from pathlib import Path
import struct


def main():
    release = os.uname().release
    if release != '7.3.0-rc6-omamobile-g00860bdedea4':
        raise SystemExit('Not the pinned Omamobile kernel')
    with gzip.open('/proc/config.gz', 'rt') as stream:
        config = set(stream.read().splitlines())
    if not {'# CONFIG_MODVERSIONS is not set', 'CONFIG_HAVE_ARCH_PREL32_RELOCATIONS=y'} <= config:
        raise SystemExit('Unexpected export format')

    bounds = {'_text', '__start___ksymtab', '__stop___ksymtab',
              '__start___kflagstab', '__stop___kflagstab'}
    offsets = {}
    names = set()
    with open('/proc/kallsyms') as stream:
        for address, _, name, *module in map(str.split, stream):
            if module:
                continue
            if name in bounds:
                offsets[name] = int(address, 16)
            elif name.startswith('__ksymtab_'):
                names.add(name.removeprefix('__ksymtab_'))
    if offsets.keys() != bounds or not offsets['_text']:
        raise SystemExit('Kernel export bounds unavailable')
    start = offsets['__start___ksymtab'] - offsets['_text']
    flags = offsets['__start___kflagstab'] - offsets['_text']
    count = offsets['__stop___kflagstab'] - offsets['__start___kflagstab']
    if not count == len(names) or offsets['__stop___ksymtab'] - offsets['__start___ksymtab'] != 12 * count:
        raise SystemExit('Unexpected export count')

    with (Path('/lib/modules') / release / 'vmlinuz').open('rb') as raw, \
            mmap.mmap(raw.fileno(), 0, access=mmap.ACCESS_READ) as image:
        def string(pos):
            offset = pos + struct.unpack_from('<i', image, pos)[0]
            end = image.find(b'\0', offset)
            if not 0 <= offset <= end:
                raise SystemExit('Invalid export string')
            return image[offset:end].decode('ascii')

        for i, expected in enumerate(sorted(names)):
            record = start + i * 12
            if string(record + 4) != expected:
                raise SystemExit('Installed Image differs from running exports')
            kind = ('EXPORT_SYMBOL', 'EXPORT_SYMBOL_GPL')[image[flags + i]]
            print('0x00000000', expected, 'vmlinux', kind, string(record + 8), sep='\t')


if __name__ == '__main__':
    main()
