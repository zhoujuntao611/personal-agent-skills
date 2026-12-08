"""One-time, reversible migration of the 18 pre-existing personal skills.

Run once with --apply. Does not execute skill helper code or download anything.
The original payloads are moved into a local ignored backup, never deleted.
"""
from __future__ import annotations
import argparse, datetime, hashlib, json, os, pathlib, shutil, subprocess, sys, tomllib

ROOT=pathlib.Path(__file__).resolve().parents[1]
USER=pathlib.Path('C:/Users/FGFGFH')
CODEX=pathlib.Path('D:/Codex/.codex')
RESEARCH={'jupyter-notebook','matplotlib','scientific-visualization','patent-disclosure-skill','uav-gnss-research-advisor'}
LEGACY={'canvas','create-hook','create-rule','create-skill','create-subagent','migrate-to-skills','shell','statusline','update-cli-config','update-cursor-settings'}
EXCLUDED={'.git','__pycache__'}

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def tree_hash(path):
 h=hashlib.sha256()
 for f in sorted((p for p in path.rglob('*') if p.is_file() and not any(x in EXCLUDED for x in p.relative_to(path).parts) and p.suffix!='.pyc'),key=lambda p:p.relative_to(path).as_posix()):
  h.update((f.relative_to(path).as_posix()+'\0'+digest(f)+'\n').encode('utf8'))
 return h.hexdigest()
def write_json(p,d):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def lexists(p):return os.path.lexists(p)
def within(p,root):return p.resolve().is_relative_to(root.resolve())
def junction(path,target):
 if lexists(path):raise RuntimeError(f'Existing entry, refuse replacement: {path}')
 path.parent.mkdir(parents=True,exist_ok=True)
 quote=lambda s:"'"+str(s).replace("'","''")+"'"
 command=f"New-Item -ItemType Junction -Path {quote(path)} -Target {quote(target)} -ErrorAction Stop | Out-Null"
 subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],check=True,capture_output=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
 if path.resolve()!=target.resolve():raise RuntimeError(f'Invalid junction: {path}')

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--apply',action='store_true');args=parser.parse_args()
 inventory=json.loads((ROOT/'registry/inventory.json').read_text('utf8'))
 if inventory['summary']['files']<80:raise RuntimeError('Inventory is incomplete')
 entries=[]
 for r in inventory['skills']:
  if r['management']!='managed':continue
  source=pathlib.Path(r['path']).parent;name=r['name'];category=r['category'];destination=ROOT/'skills'/category/name
  if source.parent not in (CODEX/'skills',USER/'.agents/skills'):raise RuntimeError('Unexpected source parent')
  if source.is_symlink() or getattr(source,'is_junction',lambda:False)():raise RuntimeError('Source already a link')
  if not source.exists() or lexists(destination):raise RuntimeError(f'Non-pristine source or destination: {name}')
  if digest(source/'SKILL.md')!=r['sha256']:raise RuntimeError(f'Source changed since audit: {name}')
  entries.append({'id':name,'name':name,'category':category,'relative_path':destination.relative_to(ROOT).as_posix(),'original_path':str(source),'sha256':r['sha256'],'tree_sha256':tree_hash(source),'provenance':r['provenance'],'redistribution':'permitted' if r['provenance']['license'] in ('MIT','Apache-2.0') else 'license-required'})
 if len(entries)!=18:raise RuntimeError(f'Expected 18 personal skills, got {len(entries)}')
 config=CODEX/'config.toml';config_bytes=config.read_bytes();config_data=tomllib.loads(config_bytes.decode('utf8'))
 projects=[]
 for s in config_data.get('projects',{}):
  p=pathlib.Path(s)
  if p.is_dir() and ((p.as_posix().lower().startswith('d:/01_') and '代码项目' not in p.as_posix()) or p.as_posix().lower() in ('d:/课题3','d:/专利2')):
   if not any(p.resolve()==pathlib.Path(x).resolve() for x in projects):projects.append(str(p))
 for p in projects:
  for e in entries:
   if e['category']=='research' and lexists(pathlib.Path(p)/'.agents/skills'/e['name']):raise RuntimeError(f'Project target exists: {p} {e["name"]}')
 print(json.dumps({'personal_skills':len(entries),'categories':{c:sum(e['category']==c for e in entries) for c in ('global','research','product','archive')},'research_projects':projects,'apply':args.apply},ensure_ascii=False))
 if not args.apply:return
 stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
 backup=ROOT/'backups'/('bootstrap-'+stamp);backup.mkdir(parents=True,exist_ok=False)
 tx={'schema_version':1,'kind':'bootstrap','backup_root':str(backup),'started_at':stamp,'status':'in-progress','config':{'path':str(config),'backup':str(backup/'config.toml'),'sha256_before':hashlib.sha256(config_bytes).hexdigest()},'skills':[],'project_links':[],'incomplete_archives':[],'compatibility_shims':[]}
 transaction=ROOT/'state'/('bootstrap-'+stamp+'.json')
 shutil.copy2(config,backup/'config.toml')
 for f in (CODEX/'AGENTS.md',USER/'.cursor/cli-config.json',USER/'.cursor/settings.json'):
  if f.is_file():
   target=backup/'configuration'/f.relative_to(f.anchor);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,target)
 write_json(transaction,tx)
 for e in entries:
  source=pathlib.Path(e['original_path']);destination=ROOT/e['relative_path'];saved=backup/'originals'/e['category']/e['name']
  if not within(saved,backup) or not within(destination,ROOT/'skills'):raise RuntimeError('Path escaped permitted management roots')
  destination.parent.mkdir(parents=True,exist_ok=True)
  shutil.copytree(source,destination,ignore=shutil.ignore_patterns('.git','__pycache__','*.pyc'))
  if tree_hash(destination)!=e['tree_sha256']:raise RuntimeError(f'Copy integrity mismatch: {source}')
  saved.parent.mkdir(parents=True,exist_ok=True)
  row=dict(e,backup_path=str(saved),canonical_path=str(destination),compatibility_link=e['category'] in ('global','product'),phase='copied')
  tx['skills'].append(row);write_json(transaction,tx)
  # Both absolute source and destination were checked above; no shell deletes/moves.
  if source.parent not in (CODEX/'skills',USER/'.agents/skills') or not within(saved,backup):raise RuntimeError('Unsafe move')
  shutil.move(str(source),str(saved));row['phase']='backed-up';write_json(transaction,tx)
  if row['compatibility_link']:junction(source,destination)
  row['phase']='migrated';write_json(transaction,tx)
 for name in ('hatch-pet','hatch-pet.broken-20260914-122738'):
  source=CODEX/'skills'/name
  if source.is_dir() and not (source/'SKILL.md').exists():
   saved=backup/'incomplete-originals'/name;destination=ROOT/'skills/archive'/name
   if lexists(destination) or not within(saved,backup):raise RuntimeError('Incomplete archive target collision')
   shutil.copytree(source,destination);saved.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(source),str(saved))
   tx['incomplete_archives'].append({'original_path':str(source),'canonical_path':str(destination),'backup_path':str(saved),'tree_sha256':tree_hash(destination)});write_json(transaction,tx)
 notebook=CODEX/'skills/jupyter-notebook';notebook.mkdir(exist_ok=False)
 notebook_scripts=ROOT/'skills/research/jupyter-notebook/scripts';junction(notebook/'scripts',notebook_scripts)
 tx['compatibility_shims'].append({'path':str(notebook),'child':'scripts','target':str(notebook_scripts),'note':'No SKILL.md; helper-only compatibility, not a globally discoverable skill.'});write_json(transaction,tx)
 for p in projects:
  for e in entries:
   if e['category']!='research':continue
   target=pathlib.Path(p)/'.agents/skills'/e['name'];source=ROOT/e['relative_path'];junction(target,source)
   tx['project_links'].append({'path':str(target),'target':str(source),'tree_sha256':e['tree_sha256']});write_json(transaction,tx)
 marker='# BEGIN personal-agent-skills research scope (2026-12-08)'
 if marker.encode() in config_bytes:raise RuntimeError('Configuration already managed')
 addition='\n\n'+marker+'\n'
 for e in entries:
  if e['category']!='research':continue
  # Preserve the hard-coded Jupyter helper path; disable only the user-scope entry.
  for root in (USER/'.codex/skills',CODEX/'skills'):
   addition+='\n[[skills.config]]\npath = '+json.dumps((root/e['name']/'SKILL.md').as_posix(),ensure_ascii=False)+'\nenabled = false\n'
 addition+='\n# END personal-agent-skills research scope\n'
 new=config_bytes.decode('utf8')+addition;tomllib.loads(new)
 if config.read_bytes()!=config_bytes:raise RuntimeError('Configuration changed concurrently; refusing overwrite')
 config.write_text(new,encoding='utf8',newline='');tx['config']['sha256_after']=digest(config)
 write_json(ROOT/'registry/managed-skills.json',{'schema_version':1,'skills':entries})
 write_json(ROOT/'registry/deployments.local.json',{'research_projects':projects,'transaction':str(transaction),'backup_root':str(backup)})
 tx['status']='complete';write_json(transaction,tx)
 write_json(ROOT/'registry/migration.json',tx)
 print(json.dumps({'status':'complete','backup':str(backup),'transaction':str(transaction),'links':len(tx['project_links'])},ensure_ascii=False))

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf8');main()
