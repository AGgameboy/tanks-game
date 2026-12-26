'use strict';

function createDeviceSave({storage, soloKey, prepareSolo, normalizeSolo}) {
  const profileKey = 'tanksDevice.profile.v1';
  const recoveryKey = 'tanksDevice.beforeRestore.v1';
  const journalKey = 'tanksDevice.pending.v1';
  const audioKey = 'tanks-game.audio';
  const stickKey = 'tanksStickSensitivity';
  const selectionKey = 'tanksPlayer';
  const legacyKeys = slot => [soloKey(slot), ...['250','240','230'].map(v => 'tanksSolo.v'+v+'.player'+slot), 'tanksSolo.player'+slot];
  const slots = [1, 2];
  const hasSave = slot => legacyKeys(slot).some(key => storage.getItem(key) !== null);
  const identity = () => ({id: Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, '0')).join(''), name: ''});
  const validIdentity = p => p && typeof p.id === 'string' && /^[0-9a-f]{32}$/.test(p.id) &&
    typeof p.name === 'string' && p.name.length <= 40 && !/[\x00-\x1f\x7f]/.test(p.name);
  const profile = () => {
    const raw = storage.getItem(profileKey);
    if (raw === null) return null;
    const p = JSON.parse(raw);
    if (p?.version !== 1 || !slots.includes(p.slot) || !p.players || !validIdentity(p.players[p.slot]) ||
        Object.keys(p.players).some(key => !slots.includes(Number(key)) || !validIdentity(p.players[key]))) {
      throw Error('プロフィールを読み込めません。');
    }
    return p;
  };
  const storeProfile = p => storage.setItem(profileKey, JSON.stringify(p));
  const restoreValues = values => {
    for (const [key, value] of Object.entries(values)) {
      if (value === null) storage.removeItem(key);
      else storage.setItem(key, value);
    }
  };
  function recover() {
    const raw = storage.getItem(journalKey);
    if (raw === null) return;
    const values = JSON.parse(raw);
    const allowed = [profileKey,recoveryKey,audioKey,stickKey,selectionKey,...slots.map(soloKey)];
    if (!values || Object.entries(values).some(([key, value]) => !allowed.includes(key) ||
        (value !== null && typeof value !== 'string'))) throw Error('復元記録を読み込めません。');
    restoreValues(values);
    storage.removeItem(journalKey);
  }
  function start(slot) {
    const existing = profile();
    if (existing) return existing;
    const occupied = slots.filter(hasSave);
    if (slot === undefined && occupied.length === 2) return null;
    slot ??= occupied[0] ?? 1;
    prepareSolo(slot);
    const players = {};
    for (const n of new Set([...occupied, slot])) players[n] = identity();
    const p = {version: 1, slot, players, revision: identity().id};
    storage.setItem(selectionKey,String(slot-1));
    storeProfile(p);
    return p;
  }
  function settings() {
    let audio;
    try { audio = JSON.parse(storage.getItem(audioKey)); } catch {}
    const level = (n, fallback) => Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : fallback;
    const stick = Number(storage.getItem(stickKey));
    return {music:level(audio?.music,35), effects:level(audio?.effects,65),
      stick:[31,42,54].includes(stick) ? stick : 42};
  }
  function snapshot(slot) {
    const p = profile();
    if (!p?.players[slot]) throw Error('書き出せるセーブがありません。');
    return {format:'tanks-device-save', version:1, player:p.players[slot], progress:prepareSolo(slot), settings:settings()};
  }
  function equal(a, b) {
    if (a === b) return true;
    if (!a || !b || typeof a !== 'object' || typeof b !== 'object' ||
        Array.isArray(a) !== Array.isArray(b)) return false;
    const keys = Object.keys(a);
    return keys.length === Object.keys(b).length && keys.every(key => Object.hasOwn(b,key) && equal(a[key],b[key]));
  }
  function validate(document) {
    if (document?.format !== 'tanks-device-save' || document.version !== 1 || !validIdentity(document.player)) {
      throw Error('対応していないセーブ形式です。');
    }
    const {music, effects, stick} = document.settings ?? {};
    if (![music,effects].every(n => Number.isFinite(n) && n >= 0 && n <= 100) ||
        ![31,42,54].includes(stick)) throw Error('設定の値が正しくありません。');
    const progress = normalizeSolo(document.progress);
    if (!equal(progress,document.progress)) throw Error('進行または装備の値が正しくありません。');
    return {player:{id:document.player.id,name:document.player.name}, progress, settings:{music,effects,stick}};
  }
  function restore(document, expected) {
    const {player, progress, settings} = validate(document);
    const p = profile();
    if (JSON.stringify(snapshot(p.slot)) !== expected) throw Error('確認後にセーブが変更されました。もう一度選んでください。');
    const slot = slots.find(n => p.players[n]?.id === player.id) ?? p.slot;
    const targetBackup = p.players[slot] ? snapshot(slot) : null;
    const changes = {
      [recoveryKey]:JSON.stringify({current:JSON.parse(expected), target:targetBackup}),
      [soloKey(slot)]:JSON.stringify(progress),
      [audioKey]:JSON.stringify({music:settings.music,effects:settings.effects}),
      [stickKey]:String(settings.stick),
      [selectionKey]:String(slot-1),
      [profileKey]:JSON.stringify({...p,slot,revision:identity().id,players:{...p.players,[slot]:player}}),
    };
    const previous = Object.fromEntries(Object.keys(changes).map(key => [key,storage.getItem(key)]));
    storage.setItem(journalKey,JSON.stringify(previous));
    try {
      restoreValues(changes);
      storage.removeItem(journalKey);
    } catch (error) {
      recover();
      throw error;
    }
  }
  function rename(name) {
    const p = profile();
    const next = {...p.players[p.slot],name:name.trim()};
    if (!validIdentity(next)) throw Error('名前は40文字以内で入力してください。');
    p.players[p.slot] = next;
    storeProfile(p);
  }
  return {start, recover, profile, snapshot, restore, validate, rename, profileKey, journalKey,
    recovery:() => JSON.parse(storage.getItem(recoveryKey))};
}

function installDeviceSave() {
  const migration = $('save-migration');
  const dialog = $('device-save');
  const status = $('device-status');
  const file = $('device-file');
  const activate = chosen => {
    deviceProfile = chosen;
    player = chosen.slot - 1;
    renderSoloTitle();
  };
  try {
    deviceSave = createDeviceSave({storage:localStorage,soloKey,prepareSolo,normalizeSolo});
    deviceSave.recover();
    const chosen = deviceSave.start();
    if (chosen) activate(chosen);
    else migration.showModal();
  } catch {
    warnSave();
  }
  migration.addEventListener('cancel', event => event.preventDefault());
  $('save-migration-choices').onclick = event => {
    const button = event.target.closest('button');
    if (!button) return;
    try {
      activate(deviceSave.start(Number(button.value)));
      migration.close();
    } catch {
      alert('選択したセーブを読み込めません。もう一方のデータは保持されています。');
    }
  };
  const showProfile = () => {
    const p = deviceSave.profile();
    const other = 3-p.slot;
    const totals = prepareSolo(p.slot).results;
    $('lifetime-results').textContent = totals ? battleResults.summary(totals) :
      '戦績は未計測です。更新後のソロのキャンペーンから記録します。';
    $('lifetime-enemies').textContent = totals ? battleResults.enemies(totals) : '';
    $('device-player-id').textContent = 'プレイヤーID ' + p.players[p.slot].id;
    $('device-name').value = p.players[p.slot].name;
    $('device-export-other').hidden = !p.players[other];
    const recovery = deviceSave.recovery();
    $('device-export-recovery').hidden = !recovery?.current;
    $('device-export-target').hidden = !recovery?.target || recovery.target.player.id === recovery.current.player.id;
    return p;
  };
  const perform = action => {
    try { action(); }
    catch (error) { status.textContent = error.message || 'セーブを操作できません。'; }
  };
  function download(data) {
    const url = URL.createObjectURL(new Blob([JSON.stringify(data,null,2)], {type:'application/json'}));
    const link = document.createElement('a');
    link.download = 'tanks-save-'+data.player.id+'.json';
    link.href = url;
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 10000);
    status.textContent = '保存先はブラウザのダウンロード一覧で確認できます。';
  }
  $('open-device-save').onclick = () => perform(() => {
    showProfile();
    status.textContent = '';
    gameMenu.close();
    dialog.showModal();
  });
  $('device-rename').onclick = () => perform(() => {
    deviceSave.rename($('device-name').value);
    showProfile();
    status.textContent = 'プレイヤー名を保存しました。';
  });
  $('device-export').onclick = () => perform(() => download(deviceSave.snapshot(deviceSave.profile().slot)));
  $('device-export-other').onclick = () => perform(() => download(deviceSave.snapshot(3-deviceSave.profile().slot)));
  $('device-export-recovery').onclick = () => perform(() => download(deviceSave.recovery().current));
  $('device-export-target').onclick = () => perform(() => download(deviceSave.recovery().target));
  $('device-import').onclick = () => file.click();
  file.onchange = async () => {
    const selected = file.files[0];
    file.value = '';
    if (!selected) return;
    try {
      if (selected.size > 65536) throw Error('セーブファイルが大きすぎます。');
      const data = JSON.parse(await selected.text());
      if (!dialog.open) return;
      const incoming = deviceSave.validate(data);
      const current = JSON.stringify(deviceSave.snapshot(deviceSave.profile().slot));
      const label = incoming.player.name || incoming.player.id;
      if (!confirm(label+' のセーブを復元しますか？ 現在のセーブを退避します。')) return;
      deviceSave.restore(data,current);
      location.reload();
    } catch (error) {
      status.textContent = error instanceof SyntaxError ? 'JSONを読み込めません。' : error.message;
    }
  };
}
