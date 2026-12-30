"""방금 바뀐 페이지를 검색엔진(IndexNow)에 알림. python3 tools/indexnow.py <이전 커밋>"""
import subprocess,sys,json,urllib.request
from urllib.parse import quote
K='8957b8557dd4f8d7ce26e546b0aa70bd';b=sys.argv[1] if len(sys.argv)>1 else 'HEAD~1'
f=subprocess.run(['git','-c','core.quotepath=off','diff','--name-only',b,'HEAD'],capture_output=True,text=True).stdout.splitlines()
U=['https://www.archdls.com/'+quote(x[:-10]) for x in f if x=='index.html' or x.endswith('/index.html')]
U=[u for u in U if '/works/housing/' not in u][:500]
if not U:print('알릴 페이지 없음');sys.exit()
r=urllib.request.Request('https://api.indexnow.org/indexnow',json.dumps({'host':'www.archdls.com','key':K,'keyLocation':f'https://www.archdls.com/{K}.txt','urlList':U}).encode(),{'Content-Type':'application/json; charset=utf-8'})
with urllib.request.urlopen(r,timeout=30) as x:print('IndexNow',x.status,len(U),'개')
