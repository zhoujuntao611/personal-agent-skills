"""Retire initial user-scope research junctions after runtime de-duplication check."""
import argparse, datetime, json, os, pathlib, sys
from bootstrap_local import ROOT, CODEX, junction, write_json
from restore_bootstrap import is_link

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
 migration=ROOT/'registry/migration.json';tx=json.loads(migration.read_text('utf8'))
 state=ROOT/'registry/deployments.local.json';loc=json.loads(state.read_text('utf8'));manifest=pathlib.Path(loc['transaction'])
 entries=[r for r in tx['skills'] if r['category']=='research']
 for r in entries:
  source=pathlib.Path(r['original_path']);target=pathlib.Path(r['canonical_path'])
  if source.parent!=CODEX/'skills' or not is_link(source) or source.resolve()!=target.resolve():raise RuntimeError(f'Unexpected research source: {source}')
 if not args.apply:
  print(json.dumps({'preview':True,'research_global_junctions_to_retire':len(entries)},ensure_ascii=False));return
 stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
 retired=ROOT/'state'/('retired-compat-'+stamp);retired.mkdir(exist_ok=False)
 tx['retired_compatibility_links']=[];tx['compatibility_shims']=[]
 for r in entries:
  source=pathlib.Path(r['original_path']);destination=retired/r['name']
  # Rename the junction object, retaining its target directory byte-for-byte.
  if not destination.resolve().is_relative_to(retired.resolve()):raise RuntimeError('Unsafe retirement path')
  os.rename(source,destination);r['compatibility_link']=False
  tx['retired_compatibility_links'].append({'old_path':str(source),'retained_link':str(destination),'target':r['canonical_path']})
  write_json(manifest,tx);write_json(migration,tx)
 notebook=CODEX/'skills/jupyter-notebook';notebook.mkdir(exist_ok=False)
 target=ROOT/'skills/research/jupyter-notebook/scripts';junction(notebook/'scripts',target)
 tx['compatibility_shims'].append({'path':str(notebook),'child':'scripts','target':str(target),'note':'Helper-only directory without SKILL.md; not globally discoverable.'})
 write_json(manifest,tx);write_json(migration,tx)
 print(json.dumps({'retired_global_research_entries':len(entries),'preserved_helper_path':str(notebook/'scripts/new_notebook.py')},ensure_ascii=False))

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf8');main()
