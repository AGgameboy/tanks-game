"""Controlled firing lanes complement the unedited stage trials."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    print(page.evaluate("""()=>{
      const check=(ok,label)=>{if(!ok)throw Error(label)};
      function scene(k,kind=1){
        stage=217;begin();$('deploy').click();
        walls=[];p.x=500;p.y=250;
        E=[tank(150,250,k),tank(230,250,kind)];
        E.forEach((e,i)=>{e.speed=0;e.cool=i?30:0});
        return E;
      }
      for(const k of [0,2,4,9,12,14,15,16,18,22,25]){
        const [s,ally]=scene(k);
        if(k===12)ally.y+=80*Math.tan(.26);
        update(.025);
        check(!B.length,'blocked '+k);
        ally.y+=100;
        for(let i=0;i<15;i++)update(.025);
        check(B.some(b=>b.owner===s),'resume '+k);
      }
      const [s,shield]=scene(0,18);
      update(.025);
      check(B.length===1,'shield lane');
      for(let i=0;i<28;i++)update(.025);
      check(!shield.alive&&s.alive,'shield induced hit');
      const [gun,mover]=scene(0);
      mover.y=340;update(.025);mover.y=250;
      for(let i=0;i<28;i++)update(.025);
      check(!mover.alive,'late ally damage');
      const [mortar,ally]=scene(24);
      ally.x=p.x-35;update(.025);check(!mortar.mark,'unsafe mortar');
      ally.x=320;for(let i=0;i<15;i++)update(.025);
      check(mortar.mark,'mortar retry');
      ally.x=p.x;p.y=100;
      advanceAbility(mortar,p,2);
      check(!ally.alive,'delayed blast damage');
      const [scatter]=scene(21);update(.025);
      check(B.length===2&&B.every(b=>b.owner===scatter),'unblocked side lanes');
      return '11 blocked lanes resumed, K18 induced hit, late friendly hit, mortar retry/damage, two safe spread lanes OK'
    }"""))
    b.close()
