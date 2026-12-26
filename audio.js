(() => {
const CONFIG = {
  key: 'tanks-game',
  tracks: {
    home: { bpm: 112, roots: [60,65,55,60],
      melody: [7,null,9,7,12,null,4,null, 4,7,9,null,12,9,7,null,
        9,null,7,4,2,null,4,7, 9,7,4,null,0,null,null,null] },
    prep: { bpm: 104, roots: [60,60,65,55], melody: [null] },
    battle: { bpm: 126, roots: [60,57,65,55],
      melody: [0,4,7,null,9,7,4,null, 7,4,0,2,3,null,7,null,
        0,null,4,5,9,null,5,4, 7,9,7,4,2,null,7,null] },
    clear: { bpm: 120, roots: [60], melody: [4,7,9,null,12,null,16,null], ending:8 },
  },
  effects: {
    fire: [[0,'noise',2200,380,.16,.32],[0,'triangle',113,58,.12,.28]],
    ricochet: [[0,'triangle',1510,630,.10,.19],[.02,'sine',2170,945,.09,.09]],
    mine: [[0,'triangle',440,570,.08,.17],[.09,'sine',760,760,.1,.15]],
    blast: [[0,'noise',2900,180,.43,.43],[0,'sine',100,33,.38,.33]],
    clear: [[0,'triangle',392,392,.14,.20],[.13,'triangle',494,494,.14,.18],[.26,'triangle',587,587,.22,.18]],
  },
};
(() => {
  'use strict';
  const settingsKey = CONFIG.key + '.audio';
  let levels = { music: 35, effects: 65 };
  try {
    const saved = JSON.parse(localStorage.getItem(settingsKey));
    for (const channel of Object.keys(levels)) {
      if (Number.isFinite(saved?.[channel])) levels[channel] = Math.max(0, Math.min(100, saved[channel]));
    }
  } catch {}

  let ctx, music, effects, noise, track, trackBus, nextBeat, step, scheduler;
  let paused = false;
  let pressure = 0, layers = 0;
  const lastEffect = new Map();
  const frequency = midi => 440 * 2 ** ((midi - 69) / 12);
  const audible = () => ctx && ctx.state === 'running' && !document.hidden;

  const sounds={}, active=new Set();
  function loadGlass(){
    for(const key of ['hit','break']){
      fetch('gem-'+key+'.wav').then(r=>r.arrayBuffer())
        .then(data=>ctx.decodeAudioData(data,buffer=>sounds[key]=buffer,()=>{}))
        .catch(()=>{});
    }
  }
  function gem(kind){
    if(!sounds[kind]||!audible()||paused||!levels.effects)return;
    try {
      const source=ctx.createBufferSource(),gain=ctx.createGain();
      source.buffer=sounds[kind];
      // Duck tails, keeping the approved level on the latest transient.
      for(const old of active)old.gain.setTargetAtTime(.1/active.size,ctx.currentTime,.004);
      gain.gain.value=kind==='hit'?.44:.58;
      source.connect(gain);gain.connect(effects);
      source.onended=()=>{active.delete(gain);gain.disconnect()};
      source.start();active.add(gain);
    }catch{}
  }
  function unlock() {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    try {
      if (!ctx) {
        ctx = new AudioContext();
        music = ctx.createGain();
        effects = ctx.createGain();
        music.gain.value = levels.music / 100;
        effects.gain.value = levels.effects / 100;
        music.connect(ctx.destination);
        effects.connect(ctx.destination);
        loadGlass();
        noise = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * .65), ctx.sampleRate);
        const samples = noise.getChannelData(0);
        let seed = 123456;
        for (let i = 0; i < samples.length; i++) {
          seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
          samples[i] = seed / 2147483648 - 1;
        }
      }
      if (ctx.state !== 'running') ctx.resume().then(syncMusic).catch(() => {});
      else if (!scheduler) syncMusic();
    } catch {}
  }

  function voice(bus, time, length, volume, type, from, to = from) {
    const envelope = ctx.createGain();
    envelope.connect(bus);
    envelope.gain.setValueAtTime(.001, time);
    envelope.gain.linearRampToValueAtTime(volume, time + .008);
    envelope.gain.exponentialRampToValueAtTime(.001, time + length);
    let source, filter;
    if (type === 'noise') {
      source = ctx.createBufferSource();
      source.buffer = noise;
      filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(from, time);
      filter.frequency.exponentialRampToValueAtTime(to, time + length);
      source.connect(filter).connect(envelope);
    } else {
      source = ctx.createOscillator();
      source.type = type;
      source.frequency.setValueAtTime(from, time);
      source.frequency.exponentialRampToValueAtTime(to, time + length);
      source.connect(envelope);
    }
    source.onended = () => {
      source.disconnect();
      filter?.disconnect();
      envelope.disconnect();
    };
    source.start(time);
    source.stop(time + length + .01);
  }

  function schedule() {
    if (!audible() || !trackBus) return;
    const theme = CONFIG.tracks[track];
    const beat = 60 / theme.bpm;
    if (nextBeat < ctx.currentTime - .12) nextBeat = ctx.currentTime + .025;
    while (nextBeat < ctx.currentTime + .18) {
      if (theme.ending && step >= theme.ending) {
        clearInterval(scheduler);
        return;
      }
      const position = step % 8;
      const root = theme.roots[Math.floor(step / 8) % theme.roots.length];
      const note = theme.melody[step % theme.melody.length];
      layers += (pressure-layers)*.18;
      if (note !== null) {
        const pitch = frequency(root+note);
        voice(trackBus,nextBeat,beat*.53,.068,'triangle',pitch);
        voice(trackBus,nextBeat,beat*.39,.022,'sine',pitch*2);
        if (track === 'battle' && layers > .03) {
          voice(trackBus,nextBeat,beat*.45,.024*layers,'sawtooth',pitch/2);
        }
      }
      if (track !== 'clear' && position%2 === 0) {
        const offbeat = position%4 === 2;
        if (track !== 'prep') {
          voice(trackBus,nextBeat,beat*.58,.058,'triangle',frequency(root-(offbeat?5:12)));
          if (offbeat) for (const tone of [4,7]) {
            voice(trackBus,nextBeat,beat*.28,.018,'triangle',frequency(root+tone));
          }
        }
        voice(trackBus,nextBeat,offbeat?.085:.11,offbeat?.035:.057,
          offbeat?'noise':'sine',offbeat?2050:84,offbeat?1350:49);
        if (track === 'battle' && layers > .03) {
          voice(trackBus,nextBeat+.09,.055,.035*layers,'noise',2900,1550);
        }
      }
      step++;
      nextBeat += beat / 2;
    }
  }

  function syncMusic() {
    clearInterval(scheduler);
    scheduler = null;
    if (trackBus) {
      const previous = trackBus;
      previous.gain.setTargetAtTime(0, ctx.currentTime, .035);
      setTimeout(() => previous.disconnect(), 240);
      trackBus = null;
    }
    if (!audible() || paused || !track || !levels.music) return;
    trackBus = ctx.createGain();
    trackBus.connect(music);
    step = 0;
    nextBeat = ctx.currentTime + .035;
    schedule();
    scheduler = setInterval(schedule, 80);
  }

  function setTrack(name) {
    if (track === name) return;
    if (name === 'battle') layers = pressure;
    track = name;
    syncMusic();
  }

  function effect(name) {
    if (!ctx || document.hidden || !levels.effects) return;
    const now = ctx.currentTime;
    const cues = CONFIG.effects[name];
    if (!cues || now - (lastEffect.get(name) ?? -1) < .065) return;
    lastEffect.set(name, now);
    for (const [delay, type, start, end, length, gain] of cues) {
      voice(effects, now + .015 + delay, length, gain, type, start, end);
    }
  }

  let movementVoice, movementStop, nextMovementUpdate = 0;
  function movement(intensity) {
    const level = audible() && !paused && levels.effects ? intensity : 0;
    if (!level) {
      if (!movementVoice || movementStop) return;
      movementVoice.output.gain.setTargetAtTime(0, ctx.currentTime, .018);
      movementStop = setTimeout(() => {
        const {sources, nodes} = movementVoice;
        for (const source of sources) source.stop();
        for (const node of nodes) node.disconnect();
        movementVoice = movementStop = null;
        nextMovementUpdate = 0;
      }, 100);
      return;
    }
    const now = ctx.currentTime;
    if (movementStop) {
      clearTimeout(movementStop);
      movementStop = null;
      nextMovementUpdate = 0;
    }
    if (now < nextMovementUpdate) return;
    nextMovementUpdate = now + .05;
    if (!movementVoice) {
      const output = ctx.createGain();
      output.gain.value = 0;
      output.connect(effects);
      const engine = ctx.createOscillator();
      engine.type = 'triangle';
      const engineGain = ctx.createGain();
      engineGain.gain.value = .18;
      engine.connect(engineGain).connect(output);

      const tread = ctx.createBufferSource();
      tread.buffer = noise;
      tread.loop = true;
      const filter = ctx.createBiquadFilter();
      filter.type = 'bandpass';
      filter.Q.value = .75;
      const rattle = ctx.createGain();
      rattle.gain.value = .22;
      tread.connect(filter).connect(rattle).connect(output);
      const cadence = ctx.createOscillator();
      const modulation = ctx.createGain();
      modulation.gain.value = .16;
      cadence.connect(modulation).connect(rattle.gain);

      const sources = [engine, tread, cadence];
      movementVoice = {
        engine, cadence, filter, output, sources,
        nodes: [...sources, engineGain, filter, rattle, modulation, output],
      };
      for (const source of sources) source.start(now);
    }
    const {engine, cadence, filter, output} = movementVoice;
    engine.frequency.setTargetAtTime(39 + 32 * level, now, .04);
    filter.frequency.setTargetAtTime(230 + 420 * level, now, .04);
    cadence.frequency.setTargetAtTime(9 + 19 * level, now, .04);
    output.gain.setTargetAtTime(.045 + .34 * level, now, .025);
  }

  document.addEventListener('pointerup', unlock, {capture: true, passive: true});
  document.addEventListener('keydown', unlock, {capture: true});
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) movement(0);
    syncMusic();
  });
  window.gameAudio = {
    gem,
    setTrack,
    pressure(value) { pressure = Math.max(0,Math.min(1,value)); },
    effect,
    movement,
    pause(value) {
      if (paused === value) return;
      paused = value;
      if (paused) movement(0);
      syncMusic();
    },
    bind(musicInput, effectsInput) {
      for (const [channel, input] of [['music', musicInput], ['effects', effectsInput]]) {
        input.value = levels[channel];
        input.addEventListener('input', () => {
          const wasMuted = levels[channel] === 0;
          levels[channel] = Number(input.value);
          try { localStorage.setItem(settingsKey, JSON.stringify(levels)); } catch {}
          if (!ctx) return;
          const bus = channel === 'music' ? music : effects;
          bus.gain.setTargetAtTime(levels[channel] / 100, ctx.currentTime, .025);
          if (channel === 'effects' && !levels.effects) movement(0);
          if (channel === 'music' && wasMuted !== (levels.music === 0)) syncMusic();
        });
      }
    },
  };
})();
})();
