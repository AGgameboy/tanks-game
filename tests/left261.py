"""Serve e244121 on 8263 and this branch on 8261."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import csv,json,base64
out=Path('review261/left')
levels=[2,3,6,8,10,28,39,47]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    def open_game(port):
        page=b.new_page(is_mobile=True,has_touch=True,service_workers='block',viewport=dict(width=844,height=390))
        page.route('https://**/*',lambda r:r.abort())
        page.add_init_script("const raf=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>f.name==='loop'?0:raf(f)")
        page.goto(f'http://127.0.0.1:{port}/')
        return page
    old=open_game(8263)
    new=open_game(8261)
    a,z=[page.evaluate('missionMaps') for page in [old,new]]
    assert len(z)==len(a)==200 and [i+1 for i in range(200) if a[i]!=z[i]]==levels
    with (out/'positions.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['stage','A_col','A_row','B_col','B_row','Ax','Ay','Bx','By'])
        for n,m in enumerate(z,1):
            (x,y),(u,v)=m['spawns']
            assert 50<=x<=200 and 50<=u<=200
            w.writerow([n,x//50,y//50,u//50,v//50,x,y,u,v])
    client=new.context.new_cdp_session(new)
    def touch(kind,*points):
        client.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[dict(x=x,y=y,id=i+1) for i,(x,y) in enumerate(points)]))
    for n in levels:
        for page,tag in [(old,'before'),(new,'after')]:
            run=page.evaluate
            run("n=>{mode='solo';stage=n;lives=5;begin()}",n)
            assert run("preparing&&!running")
            page.tap('#deploy')
            assert run('running')
            run("draw(0,0);drawStick()")
            page.screenshot(path=str(out/f'{n}-{tag}.jpg'),quality=95)
            if tag=='before':
                run('returnTitle()')
        data=run("c.toDataURL('image/jpeg',.95)")
        (out.parent/f'{n}-261.jpg').write_bytes(base64.b64decode(data.split(',')[1]))
        r=new.locator('#field').bounding_box()
        s=new.locator('#stick-pad').bounding_box()
        sx,sy=(s['x']+s['width']/2,s['y']+s['height']/2) if s else (r['x']+.12*r['width'],r['y']+.8*r['height'])
        x,y=r['x']+.75*r['width'],r['y']+.45*r['height']
        touch('Start',(sx,sy),(x,y))
        touch('Move',(sx+22,sy),(x+25,y))
        assert run('!!(move&&aim)&&stickMotion()[0]>0')
        assert run('()=>{const start=p.x;update(.025);return p.x>start}')
        touch('Cancel')
        run('returnTitle()')
        print(n,run("""n=>{
          const results=[];
          for(const side of ['solo','host']){
            stage=n;mode=side;clock=0;init();
            for(const t of [p,p2].filter(Boolean)){
              const exits=[[50,0,'R'],[-50,0,'L'],[0,-50,'U'],[0,50,'D']].filter(([dx,dy])=>{
                const q={x:t.x+dx,y:t.y+dy};
                return q.x>=50&&q.y>=50&&q.y<=450&&clearRoute(t,q,17)&&![p,p2,...E].some(o=>o&&dist(o,q)<35)
              }).map(a=>a[2]);
              const shots=E.filter(e=>e.x>400&&clearRoute(t,e,3,true)).length;
              if(!shots||exits.length<2||M.length||blocked(t.x,t.y,17)||dist(t,stick)<60)throw Error(n+' '+side+' '+exits);
              results.push([shots,exits.join('')]);
            }
            for(let i=0;i<80;i++)update(.025);
            if(!p.alive||(p2&&!p2.alive))throw Error('early hit');
          }
          mode='solo';return results
        }""",n))
    b.close()
