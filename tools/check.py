"""홈페이지 검색 상태 점검. python3 tools/check.py [--fix] [--live]
--fix  : 화면이 바뀌지 않는 것만 고침(사이트맵 누락, llms.txt 소식 목록)
--live : 운영 중인 사이트를 실제로 열어 확인(네트워크가 되는 곳에서만)"""
import re,os,sys,json,html,datetime,urllib.request,concurrent.futures as cf
from urllib.parse import unquote,quote
B='https://www.archdls.com/';FIX='--fix' in sys.argv;LIVE='--live' in sys.argv
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
E,W=[],[];pages={};red=set()
if FIX:
    sys.path.insert(0,'tools');sys.dont_write_bytecode=True;import link;link.run()
for r,ds,fs in os.walk('.'):
    ds[:]=[d for d in ds if d not in('.git','.github','tools')]
    if 'index.html' in fs:
        p=r[2:]+'/' if r!='.' else '';h=open(r+'/index.html',encoding='utf-8').read()
        if 'http-equiv="refresh"' in h: red.add(p)
        else: pages[p]=h
T,D={},{}
g=lambda x,h:html.unescape((re.search(x,h,re.S) or ['',''])[1]).strip()
for p,h in pages.items():
    t=g('<title>(.*?)</title>',h);d=g('<meta name="description" content="([^"]*)"',h);n=p or '홈'
    if not t:E.append(f'{n}: 제목 없음')
    elif t in T:E.append(f'{n}: 제목이 {T[t]}와 같음')
    T[t]=n
    if not d:E.append(f'{n}: 설명 없음')
    elif d in D:E.append(f'{n}: 설명이 {D[d]}와 같음')
    D[d]=n
    if len(d)>160:W.append(f'{n}: 설명이 {len(d)}자로 김')
    if unquote(g('rel="canonical" href="([^"]*)"',h))!=B+p:E.append(f'{n}: 대표 주소(canonical) 틀림')
    if 'noindex' in g('<meta name="robots" content="([^"]*)"',h):E.append(f'{n}: 검색 차단(noindex) 상태')
    if len(re.findall('<h1',h))!=1:E.append(f'{n}: h1 개수 이상')
    m=re.search(r'ld\+json">(.*?)</script>',h,re.S)
    try: json.loads(m[1]) if m else W.append(f'{n}: 구조화 데이터 없음')
    except Exception:E.append(f'{n}: 구조화 데이터 오류')
    if any('alt="' not in i or 'alt=""' in i for i in re.findall('<img[^>]*>',h)):E.append(f'{n}: 사진 설명(alt) 빠짐')
    if 'speculationrules' not in h:W.append(f'{n}: 속도 개선 미적용 (tools/perf.py 실행)')
    for u in re.findall(r'(?:href|src)="(/[^"]*)"',h)+[x[len(B)-1:] for x in re.findall(r'og:image" content="([^"]*)"',h)]:
        q='.'+unquote(u.split('?')[0].split('#')[0]);q+='index.html' if q.endswith('/') else ''
        if not os.path.exists(q):E.append(f'{n}: 깨진 연결 {u}')
s=open('sitemap.xml',encoding='utf-8').read();loc=[unquote(x)[len(B):] for x in re.findall('<loc>(https[^<]*)</loc>',s) if '/i/' not in x]
for x in loc:
    if x not in pages:E.append(f'사이트맵에 없는 페이지가 있음: {x}')
miss=[p for p in pages if p not in loc]
if miss and FIX:
    s=s.replace('</urlset>',''.join(f'<url><loc>{B}{quote(p)}</loc><lastmod>{datetime.date.today()}</lastmod></url>\n' for p in miss)+'</urlset>');open('sitemap.xml','w',encoding='utf-8').write(s);print('고침: 사이트맵에 추가',miss)
else: E+=[f'사이트맵에서 빠짐: {p}' for p in miss]
L=open('llms.txt',encoding='utf-8').read();N=re.findall(r'<a href="(/post/[^"]+)"><span class="sub">([^<]*)</span><span>([^<]*)</span>',pages['news/'])
sec='## 소식\n\n'+'\n'.join(f'- [{html.unescape(t)}]({B[:-1]}{u}): {d}' for u,d,t in N)+'\n'
new=(L.split('## 소식\n')[0].rstrip()+'\n\n'+sec)
if new!=L:
    if FIX:open('llms.txt','w',encoding='utf-8').write(new);print('고침: AI용 안내(llms.txt)의 소식 목록 갱신')
    else:W.append('llms.txt 소식 목록이 최신이 아님 (--fix)')
rb=open('robots.txt').read()
if re.search(r'^Disallow: /\s*$',rb,re.M):E.append('robots.txt가 전체를 막고 있음')
if LIVE:
    def get(u):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (DLS site check)'}),timeout=20) as r:return u,r.status,r.read(4000).decode('utf-8','ignore')
        except Exception as x:return u,getattr(x,'code',str(x)),''
    with cf.ThreadPoolExecutor(6) as ex:
        R=list(ex.map(get,[B+quote(p) for p in loc]+[B+x for x in('robots.txt','sitemap.xml','rss.xml','llms.txt')]))
    E+=[f'열리지 않음: {unquote(u)} ({c})' for u,c,_ in R if c!=200];print('실제로 열어본 주소',len(R))
print(f'페이지 {len(pages)}, 옛 주소 연결 {len(red)}, 사이트맵 {len(loc)}');print('오류',len(E),*E,sep='\n- ');print('참고',len(W),*W[:40],sep='\n- ');sys.exit(1 if E else 0)
