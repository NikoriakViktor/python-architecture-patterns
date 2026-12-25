"""Run every python block of each page and compare it with the text block that follows it."""
import re,sys,pathlib,subprocess,tempfile,concurrent.futures as cf
def blocks(p):
    out=[];f=None
    for l in p.read_text().split('\n'):
        m=re.match(r'(\s*)(`{3,})(\w*)',l)
        if m and f is None: f=(m[1],m[3],[])
        elif m: out.append((f[1],'\n'.join(x[len(f[0]):] for x in f[2]))); f=None
        elif f: f[2].append(l)
    return out
def run(c):
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d,'main_example.py').write_text(c)
        try: r=subprocess.run([sys.executable,'main_example.py'],cwd=d,capture_output=True,text=True,timeout=40)
        except subprocess.TimeoutExpired: return 'TIMEOUT'
        return (r.stdout+(r.stderr.strip().split('\n')[-1] if r.returncode else '')).strip()
norm=lambda s:'\n'.join(l.rstrip() for l in s.strip().split('\n'))
def page(p):
    b=blocks(p); r=[]; prev=''
    for i,(k,c) in enumerate(b):
        if k!='python': continue
        want=b[i+1][1] if i+1<len(b) and b[i+1][0]=='text' else None
        got=run(c); ok=(norm(got)==norm(want)) if want is not None else 'Error' not in got
        if not ok:
            g2=run(prev+'\n'+c); ok2=(want is None and 'Error' not in g2) or (want is not None and norm(g2).endswith(norm(want)))
            if ok2: r.append((i,'needs-previous',None,None))
            else: r.append((i,'DIFF',want,got))
        else: r.append((i,'ok' if want is not None else 'ok-no-output',None,None))
        prev+='\n'+c
    return p,r
if __name__=='__main__':
    ps=sorted(pathlib.Path(sys.argv[1]).rglob('*.md'))
    import collections; C=collections.Counter()
    with cf.ThreadPoolExecutor(6) as e:
        for p,r in e.map(page,ps):
            for i,s,w,g in r:
                C[s]+=1
                if s=='DIFF': print('##',p,'block',i,'\n--want',(w or '(none)')[:300],'\n--got',g[:300])
    print(dict(C))
    sys.exit(1 if C['DIFF'] else 0)
