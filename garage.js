'use strict';

const garage = (() => {
  const hulls = [
    {name:'スタンダード', description:'標準の走行速度・装弾数', speed:125, bullet:175, ammo:5, cost:0},
    {name:'スカウト', description:'走行速度が高い / 装弾数が少ない', speed:137, bullet:166, ammo:4, cost:3},
    {name:'ガンナー', description:'弾速と装弾数が高い / 走行速度が低い', speed:112, bullet:195, ammo:6, cost:5},
  ];
  const upgrades = [
    {name:'駆動系', description:'走行速度 +3', cost:2},
    {name:'砲身', description:'弾速 +5', cost:2},
  ];
  const unlocked = progress => progress.best >= 50;
  const bounded = (value, max) => Number.isInteger(value) && value >= 0 && value <= max ? value : 0;
  const cost = hull => hulls[hull.id].cost + hull.levels.reduce((sum, level, i) => sum + level * upgrades[i].cost, 0);
  const available = progress => Math.max(0, progress.best - 49) - progress.garage.owned.reduce((sum, hull) => sum + cost(hull), 0);

  function normalize(best, raw) {
    const owned = [{id:0, levels:[0,0]}];
    let remaining = Math.max(0, best - 49);
    if (best >= 50 && Array.isArray(raw?.owned)) {
      for (const [id, spec] of hulls.entries()) {
        const hull = raw.owned.find(entry => entry?.id === id);
        if (!hull || spec.cost > remaining) continue;
        remaining -= spec.cost;
        const levels = upgrades.map((upgrade, i) => {
          const level = Math.min(bounded(hull.levels?.[i], 2), Math.floor(remaining / upgrade.cost));
          remaining -= level * upgrade.cost;
          return level;
        });
        if (id === 0) owned[0].levels = levels;
        else owned.push({id, levels});
      }
    }
    return {selected:owned.some(hull => hull.id === raw?.selected) ? raw.selected : 0, owned};
  }

  function loadout(progress) {
    return progress.garage.owned.find(hull => hull.id === progress.garage.selected);
  }

  function stats(raw) {
    const spec = hulls[bounded(raw?.id, hulls.length - 1)];
    return {
      speed: spec.speed + 3 * bounded(raw?.levels?.[0], 2),
      bullet: spec.bullet + 5 * bounded(raw?.levels?.[1], 2),
      max: spec.ammo,
    };
  }

  function change(progress, action, id, upgrade) {
    if (!unlocked(progress) || !hulls[id]) return false;
    const collection = progress.garage;
    const owned = collection.owned.find(hull => hull.id === id);
    if (action === 'select' && owned) {
      collection.selected = id;
    } else if (action === 'buy' && !owned && available(progress) >= hulls[id].cost) {
      collection.owned.push({id, levels:[0,0]});
    } else if (action === 'upgrade' && owned && upgrades[upgrade] &&
               owned.levels[upgrade] < 2 && available(progress) >= upgrades[upgrade].cost) {
      owned.levels[upgrade]++;
    } else {
      return false;
    }
    return true;
  }

  function render(list, balance, progress, onChange) {
    const credits = available(progress);
    balance.textContent = '改修ポイント ' + credits;
    const button = (label, enabled, action) => {
      const control = document.createElement('button');
      control.type = 'button';
      control.textContent = label;
      control.disabled = !enabled;
      control.onclick = action;
      return control;
    };
    list.replaceChildren(...hulls.map((spec, id) => {
      const card = document.createElement('section');
      const title = document.createElement('h3');
      const info = document.createElement('p');
      const owned = progress.garage.owned.find(hull => hull.id === id);
      const numbers = stats(owned || {id});
      title.textContent = spec.name;
      info.textContent = spec.description + '（走行 ' + numbers.speed + ' / 弾速 ' + numbers.bullet + ' / 装弾 ' + numbers.max + '）';
      card.append(title, info);
      if (!owned) {
        card.append(button('取得 · ' + spec.cost, credits >= spec.cost, () => onChange('buy', id)));
      } else {
        const selected = id === progress.garage.selected;
        card.append(button(selected ? '搭乗中' : '搭乗する', !selected, () => onChange('select', id)));
        for (const [i, upgrade] of upgrades.entries()) {
          const level = owned.levels[i];
          const label = upgrade.name + ' ' + level + '/2（' + upgrade.description + '）';
          card.append(button(level === 2 ? label : label + ' · ' + upgrade.cost,
            level < 2 && credits >= upgrade.cost, () => onChange('upgrade', id, i)));
        }
      }
      return card;
    }));
  }

  return {unlocked, normalize, available, loadout, stats, change, render};
})();
