"""Discover readable SKILL.md paths, saving UTF-8 evidence without executing them.

Example: python scripts/scan_skills.py --root C:/ --root D:/
Writes evidence/discovery-*; does not change the installed or registered skills.
"""
import argparse, datetime, json, pathlib, shutil, subprocess, sys

def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',action='append',required=True);parser.add_argument('--out');args=parser.parse_args()
 base=pathlib.Path(__file__).resolve().parents[1]
 stamp=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).strftime('%Y%m%d-%H%M%S')
 out=pathlib.Path(args.out) if args.out else base/'evidence'/('discovery-'+stamp)
 if out.exists():raise RuntimeError(f'Refusing to overwrite an existing evidence directory: {out}')
 if not shutil.which('rg'):raise RuntimeError('ripgrep (rg) is needed; no installer will be run')
 out.mkdir(parents=True)
 result=subprocess.run(['rg','--files','--hidden','--no-ignore','-g','SKILL.md','-g','!**/.git/**',*args.root],capture_output=True)
 (out/'skill-paths.txt').write_bytes(result.stdout);(out/'scan-errors.txt').write_bytes(result.stderr)
 records={}
 for s in result.stdout.decode('utf8').splitlines():
  f=pathlib.Path(s);key=str(f.resolve()).casefold();records.setdefault(key,{'path':str(f.resolve()),'aliases':[]})['aliases'].append(str(f))
 (out/'canonical-paths.json').write_text(json.dumps(list(records.values()),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps({'output':str(out),'canonical_paths':len(records),'scan_diagnostics':len(result.stderr.decode('utf8',errors='replace').splitlines()),'rg_exit_code':result.returncode,'note':'Discovery only; no audited code executed or package installed.'},ensure_ascii=False))
 return 0 if records else 1

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf8');raise SystemExit(main())
