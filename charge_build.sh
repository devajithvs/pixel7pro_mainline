#!/usr/bin/env bash
# Offline Cheetah backport. Run in a private workspace with the extracted
# release in linux/, the three PR 388 sources in candidate/, the pinned
# compiler in llvm/, and read-only device captures in stock/. No deployment.
set -euo pipefail
export LC_ALL=C
base=$PWD
export PATH="$base/llvm/clang-r596125/bin:$base/deps/usr/bin:$PATH"
if [[ -d deps/usr/share/bison ]]; then
    export BISON_PKGDATADIR="$base/deps/usr/share/bison" M4="$base/deps/usr/bin/m4"
    export LD_LIBRARY_PATH="$base/deps/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export KBUILD_BUILD_USER=omamobile KBUILD_BUILD_HOST=omamobile-build KBUILD_BUILD_VERSION=1
export KBUILD_BUILD_TIMESTAMP='Tue Nov 24 16:52:45 UTC 2026'
export ARCH=arm64 LLVM=1 LOCALVERSION=-g00860bdedea4
# The linker hashes DWARF before modules_install strips it.
export KCFLAGS="-fdebug-prefix-map=$base=/build/cheetah"
modules=(drivers/mfd/max77759 drivers/power/supply/{max17042_battery,max77759_charger})
sha256sum --strict -c - <<'SUMS'
e8784c945de0801451b20e96d4db14e19be78d24f5cecfc87fb6a05ffebd1848  stock/config.gz
0326807ed4143be1cea31603bdbab9e8c8a972ff5741c3df753597c57f02d106  stock/vmlinux.symvers
959b230e435f491d9b3365f33f0dd1dc255723bc0d84b2aa751c44659b9cc1f6  linux/drivers/mfd/max77759.c
bf4deef85ae81b511b5bfb0f4967ea85a37ace7e5caed8c8a0d4b32c0c98eaad  linux/drivers/power/supply/max17042_battery.c
5cb760a5e72e20bffc320b805f47958131fa5ec17a9682ca119f319af67d2b9b  linux/drivers/power/supply/max77759_charger.c
7b1b0e7cb948931bff5ccc80fafc352e6cc5c41b7c74997d08ef7ac7ac116ef0  candidate/max77759.c
e2be9a04878f84b5a43cb4f9c7037db31e36d0927265128368b3008d07bbe380  candidate/max17042_battery.c
525cde4cf43359f0582e307fc6565b0b56329d033274b28071298b94762d1e5e  candidate/max77759_charger.c
SUMS
mkdir -p out reference backport
zcat stock/config.gz > out/.config
build=(make -C linux O="$base/out" -j4)
"${build[@]}" olddefconfig
diff -u <(zcat stock/config.gz) out/.config
"${build[@]}" modules_prepare
[[ $(cat out/include/config/kernel.release) == 7.3.0-rc6-omamobile-g00860bdedea4 ]]
# Single in-tree targets otherwise look only for vmlinux.o. Pass the real
# kernel's export table to modpost, keeping unresolved symbols fatal.
cat > out/device-modpost <<'SH'
#!/bin/sh
exec ./scripts/mod/modpost -i ../stock/vmlinux.symvers "$@"
SH
chmod 700 out/device-modpost
compile() {
    local m name
    "${build[@]}" MODPOST="$base/out/device-modpost" "${modules[@]/%/.ko}"
    for m in "${modules[@]}"; do
        name=${m##*/}.ko
        llvm-strip --strip-debug -o "$1/$name" "out/$m.ko"
        for field in vermagic depends alias; do
            diff -u <(modinfo -F "$field" "stock/$name") <(modinfo -F "$field" "$1/$name")
        done
        sha256sum "$1/$name"
    done
}
compile reference
# The publisher's absolute build directory is not shipped. Require the whole
# installed ELF, including every relocation, to match except its SHA-1 note.
python3 - <<'PY'
from pathlib import Path
import subprocess

for path in sorted(Path('reference').glob('*.ko')):
    stock = Path('stock') / path.name
    original, built = stock.read_bytes(), path.read_bytes()
    notes = subprocess.check_output(['readelf', '-WS', stock], text=True)
    note, = (line.split() for line in notes.splitlines() if '.note.gnu.build-id ' in line)
    offset = int(note[note.index('.note.gnu.build-id') + 3], 16)
    if original[offset:offset+16] != bytes.fromhex('04000000 14000000 03000000 474e5500'):
        raise SystemExit(f'{path}: expected GNU SHA-1 build ID')
    if original[:offset+16] != built[:offset+16] or original[offset+36:] != built[offset+36:]:
        raise SystemExit(f'{path}: release differs outside the build ID')
    print(f'{path}: release match excluding GNU build ID')
PY
for m in "${modules[@]}"; do cp -p "linux/$m.c" reference/; done
restore() {
    for m in "${modules[@]}"; do cp "reference/${m##*/}.c" "linux/$m.c"; done
}
trap restore EXIT
for m in "${modules[@]}"; do cp "candidate/${m##*/}.c" "linux/$m.c"; done
compile backport
# Check the finished modules too. These three have no module dependencies.
for m in "${modules[@]}"; do
    name=${m##*/}.ko
    llvm-nm -u -j "backport/$name" | sort -u > "backport/$name.imports"
    comm -23 "backport/$name.imports" <(cut -f2 stock/vmlinux.symvers) > "out/$name.missing"
    if [[ -s out/$name.missing ]]; then
        cat "out/$name.missing" >&2
        exit 1
    fi
    echo "$name: all imports exported by the installed kernel"
done

# Exercise the compiled driver's pure decisions on the host. This isn't a
# suspend or hardware test: no kernel interfaces or chip responses are faked.
{
    cat <<'C'
#include <assert.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
typedef uint16_t u16;
#define max(a, b) ((a) > (b) ? (a) : (b))
C
    sed -n -e '/^#define STOP_RESUME_GAP/p' -e '/^#define GUARD_NBANDS/p' \
        -e '/^static const int guard_temp_decic/,/^};/p' \
        -e '/^static int guard_classify(/,/^}/p' \
        -e '/^static int stop_resume(/,/^}/p' \
        -e '/^static int stop_set_threshold(/,/^}/p' \
        -e '/^static bool stop_next(/,/^}/p' candidate/max77759_charger.c
    sed -n -e '/^#define MAX17042_CRITICAL_SOC/p' \
        -e '/^static u16 max17042_soc_alert_th(/,/^}/p' candidate/max17042_battery.c
    cat <<'C'
int main(void)
{
    int end = 100, start = 0;
    assert(!stop_set_threshold(true, 50, &end, &start));
    assert(stop_resume(end, start) == 45);
    for (int soc = 0; soc <= 100; soc++) {
        assert(stop_next(false, soc, end, start) == (soc >= 50));
        assert(stop_next(true, soc, end, start) == (soc > 45));
        u16 wake = max17042_soc_alert_th(soc, end);
        assert((wake >> 8) == (soc < 50 ? 50 : 255));
        assert((wake & 255) == (soc < 3 ? 0 : 3));
    }
    assert(stop_set_threshold(true, 101, &end, &start) == -EINVAL);
    assert(stop_set_threshold(true, 0, &end, &start) == -EINVAL);
    assert(end == 50);
    assert(!stop_set_threshold(true, 100, &end, &start));
    assert(!stop_next(true, 99, end, start));
    assert(guard_classify(-1) == -1 && guard_classify(550) == -1);
    assert(guard_classify(0) == 0 && guard_classify(549) == 5);
}
C
} > out/charge-policy.c
cc -Wall -Werror out/charge-policy.c -o out/charge-policy
out/charge-policy
echo 'Policy passed: stop 50, resume 45, wake threshold, critical alert, invalid limits, disable, temperature bounds.'
