"""Read SKILL.md and helper sources without executing audited code."""
from __future__ import annotations
import argparse, collections, hashlib, json, os, pathlib, re, sys, tomllib
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[1]
EXCLUDED = {'.git', 'node_modules', '__pycache__', '.venv', 'venv'}
CODE_EXT = {'.py', '.ps1', '.sh', '.bash', '.js', '.mjs', '.cjs', '.ts', '.bat', '.cmd'}
RESEARCH = {'jupyter-notebook','matplotlib','scientific-visualization','patent-disclosure-skill','uav-gnss-research-advisor'}
LEGACY = {'canvas','create-hook','create-rule','create-skill','create-subagent','migrate-to-skills','shell','statusline','update-cli-config','update-cursor-settings'}
PATTERNS = {
 'subprocess-shell': re.compile(r'\bshell\s*=\s*True|\bInvoke-Expression\b|\beval\s*\('),
 'recursive-delete': re.compile(r'\bshutil\.rmtree\s*\(|\brm\s+-[a-zA-Z]*r|Remove-Item[^\n]*-Recurse'),
 'remote-install': re.compile(r'\bnpx\s+(?:--yes|-y)|\bpip\s+install\b|\bgit\s+clone\b|\buv\s+(?:pip\s+)?install\b'),
 'network': re.compile(r'\brequests\.(?:get|post)|\burlopen\s*\(|\bfetch\s*\(|\bInvoke-WebRequest\b'),
 'credential-access': re.compile(r'os\.environ\[|process\.env\.|keyring\.|\.ssh/|auth\.json'),
}

def sha(data): return hashlib.sha256(data).hexdigest()
def write_json(p, data):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def safe_url(s):
 return re.sub(r'(https?://)[^/@\s]+:[^/@\s]+@',r'\1[redacted]@',s)
def yaml_head(text):
 m=re.match(r'\A\ufeff?---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|$)',text,re.S)
 if not m:return {},'missing YAML frontmatter'
 try:
  d=yaml.safe_load(m.group(1));return (d if isinstance(d,dict) else {}),None
 except yaml.YAMLError as e:return {},str(e).splitlines()[0]

def context_tokens(text):
 # Transparent approximation, not a tokenizer measurement.
 cjk=sum(1 for c in text if '\u3400'<=c<='\u9fff')
 return round(cjk+(len(text)-cjk)/4)

def classify(p,name):
 s=p.as_posix().lower()
 if s.startswith('d:/codex/.codex/skills/.system/'):return 'system','global','host-managed'
 if s.startswith('d:/codex/.codex/skills/'):
  cat='research' if name in RESEARCH else 'global' if name=='write-without-padding' else 'product'
  return 'codex-user',cat,'managed'
 if s.startswith('c:/users/fgfgfh/.agents/skills/'):
  return 'agent-user','archive' if name in LEGACY else 'product','managed'
 if '/.codex/plugins/cache/' in s:return 'codex-plugin-cache','product' if any(k in s for k in ('figma','sites/')) else 'global','host-managed'
 if '/.codex/.tmp/' in s or '/marketplaces/' in s or '/connectors-marketplace/' in s:return 'catalog-cache','archive','reference-only'
 if '/site-packages/' in s or '/node_modules/' in s or '/uv-cache/' in s or '/.uv-' in s:return 'dependency-embedded','archive','reference-only'
 if '/.git/' in s or '/fixtures/' in s or '/snapshots/' in s or '/tests/' in s:return 'test-fixture','archive','reference-only'
 if '/.claude/skills/' in s or '/.cursor/skills/' in s or '/.agent/skills/' in s or '/.dsh/skills/' in s:return 'other-agent-skill','product','external-runtime'
 if any(k in s for k in ('/resources/','/.vscode/','/agentplugins/','/.gemini/','/agent-plugins/','claude-data/','/codex-runtimes/')):return 'other-host-builtin','global','host-managed'
 if s.startswith('d:/01_') and 'uav-gnss' in s:return 'research-source','research','reference-only'
 return 'source-or-embedded','archive','reference-only'

def provenance(folder):
 result={'source_urls':[],'license':'not-declared','license_evidence':[],'manifests':[],'git':None}
 for depth,parent in enumerate([folder,*folder.parents]):
  if depth>9 or parent==parent.parent:break
  for n in ('.codex-plugin/plugin.json','.claude-plugin/plugin.json'):
   f=parent/n
   if f.is_file():
    try:
     d=json.loads(f.read_text('utf-8-sig'));result['manifests'].append({'path':str(f),'name':d.get('name'),'version':d.get('version'),'license':d.get('license'),'homepage':d.get('homepage'),'repository':d.get('repository'),'sha256':sha(f.read_bytes())})
     if d.get('license'):result['license']=str(d['license'])
     for k in ('homepage','repository'):
      if isinstance(d.get(k),str):result['source_urls'].append(safe_url(d[k]))
    except (ValueError,OSError):pass
  for n in ('LICENSE','LICENSE.md','LICENSE.txt','LICENSE-MIT','COPYING','COPYING.md'):
   f=parent/n
   if f.is_file():
    t=f.read_text('utf8',errors='replace'); kind='MIT' if 'MIT License' in t or 'Permission is hereby granted, free of charge' in t else 'Apache-2.0' if 'Apache License' in t and 'Version 2.0' in t else 'GPL-family' if 'GNU GENERAL PUBLIC LICENSE' in t else 'license-file-review-needed'
    result['license_evidence'].append({'path':str(f),'sha256':sha(f.read_bytes()),'detected':kind,'level':depth})
    if result['license']=='not-declared':result['license']=kind
  g=parent/'.git/config'
  if g.is_file():
   text=g.read_text('utf8',errors='replace');urls=re.findall(r'^\s*url\s*=\s*(.+)$',text,re.M)
   head=parent/'.git/HEAD';rev=head.read_text('utf8').strip() if head.exists() else None
   if rev and rev.startswith('ref: '):
    ref=parent/'.git'/rev[5:];rev=ref.read_text('utf8').strip() if ref.exists() else rev
   result['git']={'root':str(parent),'urls':[safe_url(s) for s in urls],'head':rev};result['source_urls'] += [safe_url(s) for s in urls];break
  # Skill-local or plugin-local evidence must not inherit an unrelated drive/user license.
  if result['manifests']:break
 result['source_urls']=sorted(set(result['source_urls']))
 return result

def dependencies(folder,text):
 result={'metadata':{},'declarations':[],'imports':[],'commands':[],'linked_skills':[],'tools':[]}
 f=folder/'agents/openai.yaml'
 if f.is_file():
  try:result['metadata']=yaml.safe_load(f.read_text('utf-8-sig')) or {}
  except Exception as e:result['metadata']={'parse_error':str(e).splitlines()[0]}
 for pat in ('requirements*.txt','pyproject.toml','package.json','environment*.yml'):
  for f in folder.glob(pat):
   result['declarations'].append({'path':str(f),'text':f.read_text('utf8',errors='replace')[:30000]})
 result['linked_skills']=sorted(set(re.findall(r'\$([a-z][a-z0-9-]{2,63})',text)))
 result['tools']=sorted(set(re.findall(r'\b(?:mcp__[A-Za-z0-9_]+|use_figma|get_design_context|imagegen|artifactSession)\b',text)))
 result['commands']=sorted(set(re.findall(r'\b(?:python3?|node|npx|uv|pip3?|npm|pnpm|git|ffmpeg|pdftoppm|pandoc|cadquery|conda|brew|apt-get)\b',text,re.I)))
 return result

def scan_code(folder,cache):
 files=[]
 for cur,dirs,names in os.walk(folder,followlinks=False):
  dirs[:]=[d for d in dirs if d not in EXCLUDED and not pathlib.Path(cur,d).is_symlink()]
  for n in names:
   f=pathlib.Path(cur,n)
   if f.suffix.lower() not in CODE_EXT:continue
   key=str(f.resolve())
   if key not in cache:
    raw=f.read_bytes();t=raw.decode('utf8',errors='replace');findings=[]
    for i,line in enumerate(t.splitlines(),1):
     for label,pat in PATTERNS.items():
      if pat.search(line):findings.append({'kind':label,'line':i,'excerpt':line.strip()[:280],'certainty':'heuristic-needs-review'})
    imports=sorted(set(re.findall(r'^\s*(?:from|import)\s+([A-Za-z][A-Za-z0-9_]*)',t,re.M))) if f.suffix=='.py' else []
    cache[key]={'path':key,'sha256':sha(raw),'bytes':len(raw),'imports':imports,'findings':findings}
   files.append(key)
 return files

def run(paths):
 records=[];bodies={};scripts={};unread=[]
 for i,entry in enumerate(paths):
  p=pathlib.Path(entry['path'])
  try:raw=p.read_bytes();text=raw.decode('utf-8-sig');meta,err=yaml_head(text)
  except Exception as e:unread.append({'path':str(p),'error':str(e)});continue
  digest=sha(raw);bodies.setdefault(digest,text);name=str(meta.get('name') or p.parent.name)
  scope,cat,policy=classify(p,name);prov=provenance(p.parent);dep=dependencies(p.parent,text)
  code=scan_code(p.parent,scripts)
  triggers=[{'line':j,'text':line.strip()[:600]} for j,line in enumerate(text.splitlines(),1) if re.search(r'(?i)\b(use when|trigger|always use|must (?:use|invoke|read)|whenever)\b|触发|适用|使用场景',line)]
  hazards=[{'line':j,'text':line.strip()[:400]} for j,line in enumerate(text.splitlines(),1) if re.search(r'(?i)\b(any (?:task|request|response|type)|every (?:task|request)|all (?:tasks|requests))\b|必须.*(?:任何|所有)|自动安装',line)]
  desc=meta.get('description','');desc=desc if isinstance(desc,str) else str(desc)
  if not name or not desc:err=err or 'required name/description missing'
  records.append({'id':sha(str(p).casefold().encode())[:16],'name':name,'description':desc,'path':str(p),'aliases':entry.get('aliases',[]),'scope':scope,'category':cat,'management':policy,'sha256':digest,'bytes':len(raw),'characters':len(text),'lines':len(text.splitlines()),'catalog_tokens_estimate':context_tokens(name+' '+desc),'body_tokens_estimate':context_tokens(text),'frontmatter':meta,'frontmatter_error':err,'triggers':triggers,'broad_trigger_signals':hazards,'provenance':prov,'dependencies':dep,'script_paths':code})
  if (i+1)%500==0:print(f'read {i+1}/{len(paths)}',flush=True)
 counts=collections.Counter(r['category'] for r in records);groups=collections.defaultdict(list);names=collections.defaultdict(list)
 for r in records:groups[r['sha256']].append(r['id']);names[r['name']].append(r['id'])
 summary={'files':len(records),'unique_bodies':len(bodies),'categories':dict(counts),'scopes':dict(collections.Counter(r['scope'] for r in records)),'frontmatter_errors':sum(bool(r['frontmatter_error']) for r in records),'code_files':len(scripts),'heuristic_hits':sum(len(s['findings']) for s in scripts.values()),'unread':unread,'estimate_note':'CJK characters + other characters/4; not tokenizer measurement; body text is loaded on demand, not all resident.'}
 write_json(ROOT/'registry/inventory.json',{'schema_version':1,'audit_date':'2026-12-08','summary':summary,'skills':records,'duplicate_bodies':[{'sha256':k,'skill_ids':v} for k,v in groups.items() if len(v)>1],'same_names':[{'name':k,'skill_ids':v} for k,v in names.items() if len(v)>1]})
 write_json(ROOT/'registry/script-audit.json',{'note':'Static heuristic evidence only. Presence does not establish a vulnerability. No audited source was executed.','files':list(scripts.values())})
 write_json(ROOT/'evidence/skill-bodies.json',bodies)
 write_json(ROOT/'registry/unread.json',unread)
 print(json.dumps({k:(len(v) if k=='unread' else v) for k,v in summary.items()},ensure_ascii=False,default=str))

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf8');parser=argparse.ArgumentParser();parser.add_argument('paths');args=parser.parse_args();run(json.loads(pathlib.Path(args.paths).read_text('utf8')))
