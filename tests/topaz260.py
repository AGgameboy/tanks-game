from playwright.sync_api import sync_playwright
import csv,sys
writer=csv.writer(sys.stdout,lineterminator='\n')
writer.writerow('stage tactic seed clear seconds projectiles mines nearby_mines hit'.split())
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for port,n in [(8160,175),(8123,75)]:
        page=b.new_page(service_workers='block')
        page.route('https://**/*',lambda r:r.abort())
        page.goto(f'http://127.0.0.1:{port}/')
        for style in ['range','push','flank','idle']:
            for seed in range(176,196):
                result=page.evaluate("""([n,style,seed])=>{
                  Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
                  stage=n;clock=0;lives=3;keys={};playMode='replay';begin();$('deploy').click();
                  let shots=0,reason='-',close=0;const mines=new Set(),boss=E[0];
                  const hit=kill,shoot=fire;
                  kill=(t,s)=>{
                    if(t===p&&t.alive)reason=s?.blast?'mine':s?.owner===boss?(s.n<3?'bounce':'direct'):'other';
                    hit(t,s);
                  };
                  fire=(t,...a)=>{const q=shoot(t,...a);if(t===boss&&q)shots++;return q};
                  let f=0;
                  for(;f<1200&&running;f++){
                    if(style!=='idle'){
                      const alive=E.filter(t=>t.alive).sort((a,b)=>dist(a,p)-dist(b,p));
                      const target=alive.find(e=>clearRoute(p,e,3,true)),e=target||alive[0];
                      if(!e)break;
                      const d=dist(p,e);p.t=Math.atan2(e.y-p.y,e.x-p.x);
                      if(target&&(style!=='range'||d>=260))fire(p);
                      let a=target?p.t+(d<(style==='range'?310:120)?Math.PI:0):pursuit(p,e);
                      if(style==='flank')a+=1.35*Math.sin(.07*f+n%100);
                      if(style==='range'&&d<260)a=p.t+Math.PI;
                      const x=Math.cos(a),y=Math.sin(a);
                      keys={a:x<-.39,d:x>.39,w:y<-.39,s:y>.39};
                    }
                    update(.025);
                    for(const m of M)if(m.owner===boss){mines.add(m);if(dist(m,p)<95)close++}
                  }
                  kill=hit;fire=shoot;
                  return [+(!running&&p.alive),f/40,shots,mines.size,close,reason]
                }""",[n,style,seed])
                writer.writerow([n,style,seed,*result])
        page.close()
    b.close()
