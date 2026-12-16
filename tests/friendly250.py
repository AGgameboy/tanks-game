"""Run each build separately. Pass the localhost port (8137 baseline, 8123 current)."""
from playwright.sync_api import sync_playwright
import sys,json
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:'+sys.argv[1]+'/')
    page.evaluate("""()=>{
      const shoot=fire, hit=kill, split=advanceShot, children=new WeakSet();
      let record;
      fire=(t,...args)=>{
        const shot=shoot(t,...args);
        if(shot&&t.k>=0){
          record.shots++;
          record.byType[t.k]=(record.byType[t.k]||0)+1;
        }
        return shot;
      };
      advanceShot=(shot,dt)=>{
        const size=B.length,done=split(shot,dt);
        if(done)for(const child of B.slice(size))children.add(child);
        return done;
      };
      kill=(t,source)=>{
        const alive=t.alive,hp=t.hp;
        hit(t,source);
        if(!alive||t.k<0||(t.alive&&hp===t.hp))return;
        const owner=source?.owner;
        if(owner?.k>=0)record[t===owner?'self':'ally']++;
        const kind=children.has(source)?'child':source?.blast?'blast':source?.fuse?'parent':
          source?.n<owner?.bounce?'ricochet':'direct';
        record.hits.push([Math.round(record.frame*25),owner?.k??null,t.k,kind,t===owner,t.alive?'damage':'kill']);
      };
      window.trial=([n,seed,path])=>{
        record={path,seed,byType:{},self:0,ally:0,shots:0,hits:[]};
        Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
        stage=n;playMode='replay';lives=3;clock=0;keys={};begin();$('deploy').click();
        for(let f=1;running&&f<=480;f++){record.frame=f;keys={};if(path)keys[path[Math.floor((f-1)/20)%path.length]]=true;update(.025)}
        record.clear=!running&&p.alive;
        return record
      }
    }""")
    for n in [217,203,231,245,259,219,239,295]:
        rows=page.evaluate("n=>Array.from({length:64},(_,i)=>trial([n,(i+1)*7919,['','wwss','ddwwaass','ssddwwaa','wwddddssaaaa','ddddwwaassaa','wwwwssss','sssswwww'][i%8]]))",n)
        print(n,*(sum(r[k] for r in rows) for k in ['clear','ally','self','shots','frame']),flush=True)
        with open('review250/feedback217/'+sys.argv[1]+'-'+str(n)+'.json','w') as f:json.dump(rows,f)
        if n==217:print(next((r for r in rows if r['clear']),rows[0]),flush=True)
    b.close()
