"""pl268.py: the power lines of this entry's runs, from log/render_logs/<run>_power.json"""
import json,sys
from pathlib import Path
R=Path('log/render_logs')
def line(n):
    p=R/f'{n}_power.json'
    if not p.exists(): return f'- `{n}`: stopped by the agent, no summary'
    d=json.load(open(p))['run']; g,u=d['gpu'],d['ups']
    return f"- `{n}`: \"Power, whole run: {d['seconds']:.0f} s; GPU {g['energy_wh']} Wh, mean {g['mean_power_w']} W, peak {g['peak_power_w']} W, peak {g['peak_mem_mib']} MiB; UPS {u['energy_wh']} Wh, mean {u.get('mean_power_w')} W, peak {u['peak_power_w']} W, {u.get('status','ONLINE') if not isinstance(u.get('status'),(list,dict)) else ', '.join(u['status'])}\""
for n in sys.argv[1:]: print(line(n))
