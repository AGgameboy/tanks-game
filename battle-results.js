'use strict';

const battleResults = (() => {
  const counters = ['clears','kills','ms','pt','shots','hits','deaths','mines','perfect','retries','bosses','stages'];
  const number = value => Number.isSafeInteger(value) && value >= 0 ? value : 0;
  const map = (source, limit) => Object.fromEntries(
    Array.from({length:limit}, (_,i) => [i+1,number(source?.[i+1])]).filter(([,n]) => n));
  const empty = () => ({...Object.fromEntries(counters.map(k=>[k,0])), reached:0, failedStage:0, enemies:{}, best:{}});
  function normalize(source) {
    if (!source || source.version !== 1) return undefined;
    const stats = {...empty(),version:1};
    for (const k of counters) stats[k] = number(source[k]);
    stats.hits = Math.min(stats.hits,stats.shots);
    stats.reached = Math.min(200,number(source.reached));
    if (source.failedStage) stats.failedStage = Math.min(200,number(source.failedStage));
    else delete stats.failedStage;
    stats.bosses = Math.min(255,stats.bosses);
    stats.stages = Math.min(200,stats.stages);
    stats.enemies = map(source.enemies,28);
    stats.best = map(source.best,200);
    return stats;
  }
  let attempt, segment = empty(), retry = false, shots = new WeakSet(), contacts = new WeakSet();
  function start(stage) {
    attempt = {...empty(), reached:stage, retries:Number(retry), saved:empty(), seconds:0};
    retry = false;
    shots = new WeakSet();
    contacts = new WeakSet();
  }
  function shot(b) {
    if (!attempt || b.owner.k >= 0) return;
    shots.add(b);
    attempt.shots++;
  }
  function hit(b, target) {
    if (!attempt || target.k < 0 || !shots.has(b) || contacts.has(b)) return;
    contacts.add(b);
    attempt.hits++;
  }
  function defeated(t) {
    if (!attempt) return;
    if (t.k < 0) { attempt.deaths++; return; }
    attempt.kills++;
    const kind = t.k+1;
    attempt.enemies[kind] = (attempt.enemies[kind] || 0)+1;
    const boss = gems.index(attempt.reached);
    if (t.gem != null && boss >= 0 && boss < 8) attempt.bosses |= 1 << boss;
  }
  function tick(dt) {
    if (!attempt) return;
    attempt.seconds += dt;
    attempt.ms = Math.round(attempt.seconds*1000);
    if (attempt.ms-attempt.saved.ms >= 5000) checkpoint();
  }
  function add(totals, current, previous) {
    for (const k of counters) if (!['bosses','stages'].includes(k)) totals[k] += current[k]-previous[k];
    totals.reached = Math.max(totals.reached,current.reached);
    totals.bosses |= current.bosses;
    for (const [kind,n] of Object.entries(current.enemies)) {
      totals.enemies[kind] = (totals.enemies[kind] || 0)+n-(previous.enemies[kind] || 0);
    }
    return totals;
  }
  function merge(existing, completed, earned) {
    if (!attempt) return existing;
    const stats = add(normalize(existing) ?? {...empty(),version:1},attempt,attempt.saved);
    stats.pt += earned;
    if (completed) {
      stats.clears++;
      if (attempt.deaths === 0 && stats.failedStage !== completed) stats.perfect++;
      delete stats.failedStage;
      if (!stats.best[completed]) stats.stages++;
      stats.best[completed] = Math.min(stats.best[completed] ?? Infinity,Math.max(1,attempt.ms));
    }
    if (!completed && attempt.deaths) {
      if (lives) stats.failedStage = attempt.reached;
      else delete stats.failedStage;
    }
    return stats;
  }
  function committed() {
    if (attempt) attempt.saved = {...empty(),...Object.fromEntries(counters.map(k=>[k,attempt[k]])),enemies:{...attempt.enemies}};
  }
  function checkpoint() {
    if (!attempt || !rewardsEnabled() || !deviceProfile) return;
    const progress = loadSolo();
    if (writeSolo({...progress,results:merge(progress.results,0,0)})) committed();
  }
  function finish(won, earned, total, previousBest) {
    if (!attempt) return null;
    attempt.clears = Number(won);
    attempt.pt = earned;
    attempt.perfect = Number(won && !attempt.deaths && segment.failedStage !== attempt.reached);
    segment.failedStage = won ? 0 : attempt.reached;
    add(segment,attempt,empty());
    const result = {stage:attempt.reached,kills:attempt.kills,shots:attempt.shots,hits:attempt.hits,
      ms:attempt.ms,earned,lives,best:loadSolo().results?.best[attempt.reached] || 0,
      record:won && rewardsEnabled() && !!loadSolo().results?.best[attempt.reached] &&
        (!previousBest || attempt.ms < previousBest),total:total ? {...segment,enemies:{...segment.enemies}} : null};
    attempt = null;
    retry = !won;
    if (total) segment = empty();
    return result;
  }
  function reset() {
    checkpoint();
    attempt = null;
    segment = empty();
    retry = false;
  }
  const time = ms => (number(ms)/1000).toFixed(1)+'秒';
  const accuracy = a => a.shots ? (100*number(a.hits)/number(a.shots)).toFixed(1)+'%' : '—';
  const bossCount = mask => Array.from({length:8},(_,i)=>(mask>>i)&1).reduce((a,b)=>a+b,0);
  function summary(t) {
    return '到達 '+t.reached+'面 / クリア '+t.clears+'回 / 撃破 '+t.kills+
      ' / 時間 '+time(t.ms)+' / 獲得 '+t.pt+' PT / 発射 '+t.shots+' / 命中率 '+accuracy(t)+
      ' / 被撃破 '+t.deaths+' / 地雷 '+t.mines+' / ボス '+bossCount(t.bosses)+
      '/8 / ノーミス '+t.perfect+' / 再挑戦 '+t.retries;
  }
  const enemies = t => Object.entries(t.enemies).map(([key,n])=>
    (guideData[Number(key)-1]?.[0] ?? '敵種 '+key)+' '+n).join(' / ') || '—';
  function text(result) {
    if (!result) return '';
    return 'STAGE '+number(result.stage)+' / 撃破 '+number(result.kills)+
      ' / '+time(result.ms)+' / 発射 '+number(result.shots)+' / 命中率 '+accuracy(result)+
      ' / 残機 '+number(result.lives)+' / 獲得 '+number(result.earned)+' PT'+
      ' / ベスト '+(result.best ? time(result.best)+(result.record?' 更新':''):'未計測');
  }
  return {normalize,start,shot,hit,defeated,tick,checkpoint,merge,committed,finish,reset,summary,enemies,text,
    mine(t){if(attempt && t.k<0) attempt.mines++;}};
})();
