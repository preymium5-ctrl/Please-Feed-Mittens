"""Puts the finished house in one file, public/house/house.pack: a length, an index, then geometry, pictures and light."""
import json, struct
from pathlib import Path
R = Path(__file__).parent.parent; S = R/'art/house/out'; info = json.loads((S/'house.json').read_text()); mats = {m['mat'] for m in info['meshes']}; blob = bytearray(); index = {}
files = [S/'house.bin']+[p for p in sorted((S/'tex').glob('*.jpg')) if p.stem.removesuffix('_n') in mats]+sorted((S/'light').glob('*.jpg'))
for p in files: index[p.stem if p.parent.name != 'light' else 'light'+p.stem] = [len(blob), p.stat().st_size]; blob += p.read_bytes(); blob += b'\0'*(-len(blob) % 4)
info['files'] = index; h = json.dumps(info, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); (R/'public/house').mkdir(exist_ok=True); (R/'public/house/house.pack').write_bytes(struct.pack('<I', len(h))+h+blob); print('house.pack', round((len(h)+len(blob))/1e6, 1), 'MB,', len(files), 'parts')
