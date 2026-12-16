"""Ports 8160,8260,8261 serve 2.5.0,2.6.0,2.6.1 respectively."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,json
out=Path('review261')
def png(name,url):
    (out/(name+'.png')).write_bytes(base64.b64decode(url.split(',')[1]))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    def openpage(port):
        p=b.new_page(service_workers='block',viewport={'width':844,'height':390},has_touch=True)
        p.route('https://**/*',lambda r:r.abort())
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto(f'http://127.0.0.1:{port}/')
        return p
    old=openpage(8260);new=openpage(8261);base=openpage(8160)
    sample="""([first,last])=>{
      const snapshots=[];
      for(const side of ['solo','host']){
        mode=side;
        for(let n=first;n<=last;n++){
          if(n!==25&&n<50)continue;let seed=17;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          stage=n;clock=0;init();
          const get=()=>[walls,E.map(({gem,...e})=>e),B.map(({owner,...q})=>[E.indexOf(owner),q]),M.map(m=>[m.x,m.y,m.time]),p.alive];
          const start=JSON.stringify(get());
          for(let i=0;i<160&&p.alive;i++)update(.025);
          snapshots.push([missionMaps[n-1].delay,start,JSON.stringify(get())]);
        }
      }return snapshots
    }"""
    a=old.evaluate(sample,[1,200]);z=new.evaluate(sample,[1,200])
    assert len(a)==304 and a==z
    print('152 matched solo + host at start and up to 160 ticks')
    catalog=new.evaluate("""()=>missionMaps.slice(0,49).flatMap((m,i)=>{
      stage=i+1;if(stage===25)return [];mode='solo';init();
      return [[stage,m.source,E.map(e=>guideData[e.k][0]).join('・'),m.delay,E.filter(e=>clearRoute(p,e,3,true)).length,!!previews[stage]]]
    })""")
    (out/'opening.json').write_text(json.dumps(catalog,ensure_ascii=False))
    for n,src,_,delay,count,preview in catalog:
        if not preview:continue
        assert count
        for page,num,v in [(base,src,250),(old,n,260),(new,n,261)]:
            data=page.evaluate("""n=>{stage=n;mode='solo';clock=0;init();draw(0,0);return c.toDataURL('image/jpeg',.95)}""",num)
            (out/f'{n}-{v}.jpg').write_bytes(base64.b64decode(data.split(',')[1]))
            if n==13:
                png(f'full13-{v}',page.evaluate('c.toDataURL()'))
    b.close()
