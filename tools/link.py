"""소식과 프로젝트를 구조화 데이터로 서로 잇고, RSS에 본문 전체를 담음. 화면은 바뀌지 않음."""
import re,os,json,html,sys
from urllib.parse import unquote
B='https://www.archdls.com/'
def run():
    LD=re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)',re.S);M={};ch=0
    rd=lambda p:open(p,encoding='utf-8').read()
    news=re.findall(r'<a href="/(post/[^"]+)/"><span class="sub">([^<]*)</span><span>([^<]*)</span>',rd('news/index.html'))
    body={}
    for u,d,t in news:
        p=unquote(u);h=rd(p+'/index.html');m=LD.search(h)
        for x in json.loads(m[2])['@graph']:
            if x.get('@type')=='BlogPosting' and 'about' in x:M.setdefault(x['about']['url'],[]).append({'@type':'Article','headline':html.unescape(t),'url':B+u+'/','datePublished':d.replace('.','-')})
        b=re.search(r'<article class="post">(.*?)</article>',h,re.S)[1];b=re.split('</h1>',b,maxsplit=1)[1]
        b=re.sub(r'<(iframe|script|button|video)\b.*?</\1>','',b,flags=re.S);o=[]
        for k in re.finditer(r'<p[^>]*>(.*?)</p>|<img src="(/i/[^"]+)"[^>]*?alt="([^"]*)"',b,re.S):
            o.append(f'<p>{re.sub("<[^>]+>","",k[1]).strip()}</p>' if k[1] is not None else f'<p><img src="{B[:-1]}{k[2]}" alt="{k[3]}"></p>')
        body[unquote(B+u+'/')]=''.join(o).replace(']]>',']]&gt;')
    for url,L in M.items():
        p=url[len(B):]+'index.html';h=rd(p);m=LD.search(h);j=json.loads(m[2])
        for x in j['@graph']:
            if x.get('@id','').endswith('#work'):x['subjectOf']=L
        n=h[:m.start(2)]+json.dumps(j,ensure_ascii=False).replace('</','<\\/')+h[m.end(2):]
        if n!=h:open(p,'w',encoding='utf-8').write(n);ch+=1
    r=rd('rss.xml');o=r
    if 'xmlns:content' not in r:r=r.replace('<rss version="2.0"','<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/"',1)
    def it(k):
        s=re.sub(r'<content:encoded>.*?</content:encoded>','',k[0],flags=re.S);u=unquote(html.unescape(re.search('<link>(.*?)</link>',s)[1]))
        return s.replace('</item>',f'<content:encoded><![CDATA[{body[u]}]]></content:encoded></item>') if body.get(u) else s
    r=re.sub(r'<item>.*?</item>',it,r,flags=re.S)
    if r!=o:open('rss.xml','w',encoding='utf-8').write(r);ch+=1
    if ch:print('고침: 소식·프로젝트 연결 정보와 RSS 본문',ch)
if __name__=='__main__':os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));run()
