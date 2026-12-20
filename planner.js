(function (root) {
  // Порядок станцій по кільцю (за офіційним сайтом kyivcityexpress.uz.gov.ua); після останньої знову перша.
  const STATIONS = [
    ["Святошин", ["М1"]], ["Берестейська", ["М1"]], ["Сирець", ["М3"]], ["Пріорка", []],
    ["Куренівка", []], ["Почайна", ["М2"]], ["Райдужний", ["Т4", "Т5"]], ["Воскресенка", []],
    ["Микільська Слобідка", []], ["Лівобережна", ["М1"]], ["Русанівка", []], ["Дарниця", []],
    ["Березняки", []], ["Видубичі", ["М3"]], ["Київ-Деміївський", []], ["Протасів Яр", []],
    ["Вокзальна", ["М1", "Т1", "Т3"]], ["Караваєві Дачі", []], ["Київ-Волинський", []],
    ["Борщагівка", ["Т1", "Т4"]],
  ].map(([name, badges]) => ({ name, badges }));

  const N = STATIONS.length;
  const idx = (name) => STATIONS.findIndex((s) => s.name === name);

  function walk(from, to, step) {
    const stops = [STATIONS[from].name];
    let i = from;
    while (i !== to) { i = (i + step + N) % N; stops.push(STATIONS[i].name); }
    return stops;
  }

  // Два напрямки руху по кільцю між двома станціями.
  function route(fromName, toName) {
    const a = idx(fromName), b = idx(toName);
    if (a < 0 || b < 0 || a === b) return null;
    return { forward: walk(a, b, 1), backward: walk(a, b, -1) };
  }

  const toMin = (t) => { const [h, m] = t.split(":").map(Number); return h * 60 + m; };

  // Найближчі рейси з розкладу: потяг має проїжджати from, а потім to.
  function nextTrains(schedule, from, to, nowMin, weekday, limit) {
    const out = [];
    for (const tr of (schedule && schedule.trains) || []) {
      if (Array.isArray(tr.days) && tr.days.length && !tr.days.includes(weekday)) continue;
      const st = tr.stops || [];
      for (let a = 0; a < st.length; a++) {
        if (st[a].s !== from) continue;
        let b = -1;
        for (let k = a + 1; k < st.length; k++) if (st[k].s === to) { b = k; break; }
        if (b < 0) continue;
        const dep = toMin(st[a].t);
        let arr = toMin(st[b].t);
        if (arr < dep) arr += 1440;
        if (dep >= nowMin) out.push({ code: tr.code || "", dep: st[a].t, arr: st[b].t, dur: arr - dep, stops: b - a });
        break;
      }
    }
    out.sort((x, y) => toMin(x.dep) - toMin(y.dep));
    return out.slice(0, limit || 6);
  }

  const api = { STATIONS, route, toMin, nextTrains };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.KCE = api;
})(this);
