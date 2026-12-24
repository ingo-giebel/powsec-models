from pathlib import Path as P
import sys,json,re,os,subprocess
a,b,c=[P('..')/('round3-'+x) for x in ('direction','horizon','adaptive')]
def load(f): return json.loads(f.read_text())
def show(s):
 name,*parts=s.split(':'); d={'a':a,'b':b,'c':c}.get(name[0]);f=name[1:];f={'p':'PROTOCOL.md','r':'REPORT.md','':'results.json'}.get(f,'scripts/'+f+'.py' if '.' not in f else f)
 if d: txt=(d/f).read_text()
 else:txt=subprocess.check_output(['git','-C','../../repository','show','9f4b8cd062455e815c13954941e855c6c0d1738f:'+('paper/paper.qmd' if name=='q' else 'forecasts/README.md')],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'),text=True)
 print(name);active=False
 for i,l in enumerate(txt.splitlines(),1):
  if name=='q' and re.match(r'^#+ ',l): active=bool(re.search(r'#sec-(price-direction|coins|volume|stress)\}',l))
  if name=='q' and not active:continue
  if l and (not parts or any((int(p.split('-')[0])<=i<=int(p.split('-')[-1])) if re.fullmatch('[0-9-]+',p) else re.search(p,l,re.I) for p in parts)):print(i,l)
if __name__=='__main__':
 for s in sys.argv[1:]: show(s)
