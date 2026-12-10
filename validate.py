"""Validate before publishing a static copy. --build emits the local-file browser bundle ONLY after passing."""
import sys,json
from portfolio import P,read,validate
d=validate(read('data/rates.json')); blob='/* Generated from validated data/rates.json. Do not edit. */\nglobalThis.RATES='+json.dumps(d,ensure_ascii=False,separators=(',',':'))+';\n'
if '--build' in sys.argv:(P/'rates.js').write_text(blob,encoding='utf8',newline='\n')
if not (P/'rates.js').exists() or (P/'rates.js').read_text(encoding='utf8')!=blob:raise SystemExit('Stale JS rates; run python validate.py --build after manual issuer review.')
print('Valid: machine-checked schema, source references, dates, marginal bands and byte-equivalent JS payload.')
