"""Reuse unchanged assertions with 2.6 stage IDs, budgets and garage entry points.
Run in a disposable checkout since the 2.5 scripts write screenshots.
"""
from pathlib import Path
import sys
cases={
'projectiles241':[('2.5.0','2.6.0')],
'enemies250':[('stage=152;', "stage=typeof sourceIds==='undefined'?152:52;")],
'gemReview':[('300','200')],
'commanders250':[('125,301','25,201'),('n/25-5','n/25-1'),('points===n','points===budgetAt(n)'),('n===300','n===200')],
'coop240':[('stage=200','stage=100'),('stage===200','stage===100'),('125,301','25,201'),('stage//25-4','stage//25'),('    guest.wait_for_function("preparing")','''    guest.evaluate("writeSolo(normalizeSolo({best:200,style:[4,1,3,1,2,3]}))")
    guest.wait_for_function("preparing")''')],
'turn250':[],
'prices250':[('2.5.0','2.6.0'),('s.best','s.legacy'),('best:300','best:0'),('best:24,stage:25','legacy:24,best:8,stage:9'),('best:28,stage:29','legacy:28,best:9,stage:10')],
'briefing250':[("$('upgrade').disabled","!$('upgrade').disabled"),("    page.locator('#garage-list button').nth(8)","    page.tap('#shell')\n    page.locator('#garage-list button').nth(8)"),("points===14","points===62"),("stage<=300","stage<=200"),("279","179"),("278","178"),("600 preparation","400 preparation")],
'balance':[('stage<=300','stage<=200')],
'touch250':[('279','179'),('278','178')],
'refund250':[('best:300,stage:225','best:200,stage:125')],
'title217':[('199+slot','99+slot'),('best:300','best:200'),('201','101'),('217','117'),('feedback117','feedback217'),('            run(\'late()\')','            page.wait_for_function("closes===1&&destroys===1");run(\'late()\')')],
'lanes217':[('stage=217','stage=117')],
'picker250':[("        click('#customize')\n        assert","        click('#modes form button');click('#garage-open');click('#customize')\n        assert"),("click('#extras')\n            click('#customize')","click('#garage-open')\n            click('#customize')"),("click('#modes form button')\n        for i","click('#garage-dialog form button')\n        for i"),('(4,6),(5,7),(24,7),(25,8),(50,9),(100,11),(300,20)','(1,6),(3,7),(9,8),(100,18),(200,20)'),('300','200'),("'299'","'199'")]
}
for case in sys.argv[1:] or cases:
    name='tests/'+case+'.py'
    s=Path(name).read_text()
    for old,new in cases[case]:
        assert old in s,old
        s=s.replace(old,new)
    print(name,flush=True)
    sys.argv=[name]
    exec(compile(s,name,'exec'),{'__name__':'__main__','__file__':name,'sys':sys})
