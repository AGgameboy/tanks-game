"""Capture approved and integrated Canvas drawings, and a fixed-step damage sequence."""
from pathlib import Path
import base64,subprocess,hashlib
from playwright.sync_api import sync_playwright
out=Path('review250/gem-bosses')
source=(out/'approved-prototype.html').read_bytes()
assert hashlib.sha256(source).hexdigest()=='74953ded7f1436eb4dc54fa458fa8e240354e71db793bcee99f84fe051e3296e'
def decode(uri):return base64.b64decode(uri.split(',')[1])
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',viewport={'width':844,'height':390},has_touch=True)
    page.route('https://**/*',lambda r:r.abort())
    page.add_init_script('window.requestAnimationFrame=()=>0')
    page.goto('http://127.0.0.1:8123/')
    run=page.evaluate
    run('()=>{'+ '\n'.join(source.decode().splitlines()[104:193])+';window.reference=tank}')
    sheet=run("""()=>{
      const canvas=document.createElement('canvas');canvas.width=1060;canvas.height=970;
      const ctx=canvas.getContext('2d');ctx.fillStyle='#302820';ctx.fillRect(0,0,1060,970);
      ctx.fillStyle='#fae5bc';ctx.font='bold 18px sans-serif';
      ctx.fillText('TANKS   /   2.5.0      APPROVED  ×2                         GAME  ×2                         GAME  1:1             HIT  1:1',25,38);
      gems.specs.forEach((s,i)=>{
        const y=100+i*90;
        ctx.fillStyle='#ebc38e';ctx.fillRect(218,y-43,820,86);
        ctx.fillStyle='#fae5bc';ctx.fillText(s.stage+'   '+s.name,20,y+6);
        const t={x:0,y:0,a:0,t:-.12,gem:i,k:13,alive:true,hp:s.hp,armor:s.hp};
        const pixels=(x,approved)=>{
          const tile=document.createElement('canvas');tile.width=156;tile.height=86;
          const a=tile.getContext('2d');a.translate(78,43);a.scale(2,2);
          if(approved)reference(a,0,0,i,1,0,-.12);
          else drawTank(t,a,true);
          ctx.drawImage(tile,x-78,y-43);
          return a.getImageData(0,0,156,86).data;
        };
        const old=pixels(350,true),current=pixels(600,false);
        if(old.some((v,j)=>v!==current[j]))throw Error('pixels '+i);
        t.x=800;t.y=y;drawTank(t,ctx);t.x=950;t.hp=2;drawTank(t,ctx);
      });
      return canvas.toDataURL();
    }""")
    (out/'comparison.png').write_bytes(decode(sheet))
    run("""()=>{
      writeSolo(normalizeSolo({seen:[13],best:300,stage:300}));
      if(loadSolo().gemSeen.length!==8)throw Error('legacy');
      showGuide();if(document.querySelectorAll('#gem-entries canvas').length!==10)throw Error('guide');
      $('codex').close();stage=300;begin();
    }""")
    page.screenshot(path=out/'prep.png')
    run("""()=>{$('deploy').click();const e=E[0];e.a=.2;e.t=2.9;draw(.01,0)}""")
    page.screenshot(path=out/'battle.png')
    cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','20','-i','-']
    filters=[]
    for i,(name,delay,level) in enumerate([('hit',600,.44),('break',1750,.58)]):
        cmd+=['-i','gem-'+name+'.wav']
        filters.append(f'[{i+1}:a]volume={level},adelay={delay}:all=1[a{i}]')
    cmd+=['-filter_complex',';'.join(filters)+';[a0][a1]amix=inputs=2:normalize=0,apad[a]','-map','0:v','-map','[a]','-shortest','-pix_fmt','yuv420p','-c:v','libx264','-movflags','+faststart',str(out/'impact.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for f in range(65):
            frame=run("""f=>{
              const e=E[0];
              if(!f){while(e.hp>2)kill(e);gems.reset();e.glint=0}
              if(f===12||f===35)kill(e);
              draw(.05,50*f);
              e.glint=Math.max(0,e.glint-.05);
              const crop=document.createElement('canvas');crop.width=768;crop.height=432;
              crop.getContext('2d').drawImage(c,Math.min(c.width-256,Math.max(0,e.x+26-128)),Math.max(0,Math.min(c.height-144,e.y+26-72)),256,144,0,0,768,432);
              return crop.toDataURL();
            }""",f)
            ff.stdin.write(decode(frame))
    assert ff.returncode==0
    print('10 approved pairs pixel-identical, 8 legacy records, 10 guide icons, prep, battle, hit and break OK')
    b.close()
