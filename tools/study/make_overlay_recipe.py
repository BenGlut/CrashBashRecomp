#!/usr/bin/env python3
"""make_overlay_recipe.py: write aot/overlays.json from the disc in ISO/ (addresses, sizes and hashes only, no game data).
With --check, only compare. The disc's own table gives each part's place; the load addresses were read in the code (NOTES.md)."""
import glob, hashlib, json, os, struct, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); OUT = f'{ROOT}/aot/overlays.json'
EXE_LBA, EXE_SIZE, DAT_LBA, TABLE, ENGINE, SLOT = 23, 438272, 239, 0x8004EA64, 0x8007A498, 0x800B29B8
NAMES = {1077: 'chase', 1078: 'n2o', 1079: 'bonk', 1080: 'dino', 1081: 'spin', 1083: 'titles', 1084: 'race', 1088: 'papu', 1089: 'bash', 1348: 'engine'}
binary = glob.glob(f'{ROOT}/ISO/*.bin')[0]; disc = open(binary, 'rb')
def read(lba, size):
    out = b''
    for i in range((size + 2047) // 2048): disc.seek((lba + i) * 2352 + 24); out += disc.read(2048)
    return out[:size]
exe = read(EXE_LBA, EXE_SIZE); extents, values = [], {}
for i, name in sorted(NAMES.items()):
    at = TABLE + 8 * i; sector, size = struct.unpack_from('<2I', exe, at - 0x80010000 + 0x800)
    values[f'0x{at:08X}'], values[f'0x{at + 4:08X}'] = f'0x{sector:08X}', f'0x{size:08X}'
    body = read(DAT_LBA + sector, size)
    if name == 'engine':                     # code only, up to the delay slot of the last jr $ra: data and the slot's place follow
        body = body[:max(o for o in range(0, size - 3, 4) if body[o:o + 4] == b'\x08\x00\xe0\x03') + 8]
    body = body[:len(body) & ~3]             # some files end on half a word, in data
    extents.append(dict(file='CRASHBSH/CRASHBSH.DAT', file_offset=f'0x{sector * 2048:X}', base='0x0', address='0x0', size=f'0x{len(body):X}',
                        sha256=hashlib.sha256(body).hexdigest(), load_addr=f'0x{ENGINE if name == "engine" else SLOT:08X}'))
    if name == 'engine': extents[-1]['entry_pointer_offsets'] = ['0x0', '0x4', '0x8', '0xC']     # the table through which the EXE calls it
whole = hashlib.sha256(); disc.seek(0)
while block := disc.read(1 << 22): whole.update(block)
recipe = {
    'schema': 'psxrecomp AOT methods v1', 'game_id': 'SCES-02834',
    '_comment': [
        'Crash Bash PAL (SCES-02834). SCES_028.34 (0x80010000, 0x6A800 bytes) stays resident. The archive CRASHBSH/CRASHBSH.DAT',
        'holds everything else; the EXE finds each part through 1,349 {sector, size} pairs at 0x8004EA64 (offset = sector x 2048).',
        'Fifteen parts are code: the engine (1348), loaded once at 0x8007A498, and fourteen that share the slot at 0x800B29B8.',
        'The engine is listed up to the end of its code: its file goes on over the slot. Listed, in the order of their number: ' + ', '.join(f'{i} {n}' for i, n in sorted(NAMES.items())) + '.',
        'Not listed: 848 polar, 1082 hub, 1085 arkenoid, 1086 pogo, 1087 tank. Their first 0x2000 bytes are scrambled on the disc and',
        'the game restores them itself with a value read from the disc\'s subchannel, so the runtime overlay cache compiles them.',
        'Written by tools/study/make_overlay_recipe.py.'],
    'disc_hashes': {'sha256': whole.hexdigest()},
    'checks': [{'method': 'words', 'file': 'SCES_028.34', 'file_offset': '0x800', 'base': '0x80010000', 'values': values}],
    'cross_image_call_roots': True,
    'images': [{'method': 'fixed_address_extents', 'allow_missing': True, 'extents': extents}],
    'generic_exclude_files': [{'files': ['SPYRO3/SPYRO3.EXE'], 'reason': 'a demo of another game, out of scope'}],
    'static_output': 'generated/overlays_static.c', 'expected_records': len(extents)}
text = json.dumps(recipe, indent=1) + '\n'
if '--check' in sys.argv:
    same = open(OUT, encoding='utf-8').read() == text; print('recipe: OK' if same else 'recipe: aot/overlays.json differs'); sys.exit(not same)
open(OUT, 'w', encoding='utf-8').write(text); print(f'{len(extents)} images')
