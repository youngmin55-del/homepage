# 사진 불러오기 속도 개선: 새로 만든 페이지에 적용. 화면은 바뀌지 않음. 이미 적용된 페이지는 건너뜀.
import re,os,glob,sys
from PIL import Image
R=sys.argv[1] if len(sys.argv)>1 else '.';a0=b0=0
for f in glob.glob(R+'/t/*.jpg'):
    w=f[:-3]+'webp'
    if not os.path.exists(w): Image.open(f).convert('RGB').save(w,quality=82)
    a0+=os.path.getsize(f);b0+=os.path.getsize(w)
print('thumb MB',a0/1e6,b0/1e6)
SPEC='<script type="speculationrules">{"prefetch":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}</script>\n'
AH='''<script>/*ahead*/addEventListener('load',()=>{if(navigator.connection&&navigator.connection.saveData)return;const L=[...document.querySelectorAll('main img[loading=lazy]')],e=i=>{i.loading='eager'};if(innerWidth>820)L.filter(i=>i.closest('.grid')).forEach(e);const o=new IntersectionObserver(E=>E.forEach(x=>{if(x.isIntersecting){e(x.target);o.unobserve(x.target)}}),{rootMargin:'250% 0px'});L.filter(i=>!i.closest('.grid')&&!i.closest('.hero')).forEach(i=>o.observe(i))})</script>\n'''
n=0;first=[]
def thumbs(h):
    k=[0]
    def s(m):
        k[0]+=1;x=m[0].replace('.jpg"','.webp"')
        if k[0]<=6: x=x.replace(' loading="lazy"',' fetchpriority="high"' if k[0]<=3 else '')
        return x
    return re.sub(r'<img src="/t/[^"]+\.jpg"[^>]*>',s,h)
P=[os.path.join(r,'index.html') for r,_,fs in os.walk(R) if '.git' not in r and 'index.html' in fs]
P.sort(key=lambda p:p!=R+'/works/index.html')
for p in P:
    h=open(p).read()
    if 'http-equiv="refresh"' in h or 'speculationrules' in h: continue
    h=thumbs(h)
    if p==R+'/works/index.html': first=re.findall(r'<img src="(/t/[^"]+)"',h)[:6]
    x=SPEC+(AH if 'loading="lazy"' in h and p!=R+'/index.html' else '')
    if p==R+'/index.html': x+="<script>addEventListener('load',()=>setTimeout(()=>{if(!(navigator.connection&&navigator.connection.saveData))"+str(first)+".forEach(u=>{new Image().src=u})},1500))</script>\n"
    assert h.count('</body>')==1;h=h.replace('</body>',x+'</body>');open(p,'w').write(h);n+=1
print(n,'pages',first)
