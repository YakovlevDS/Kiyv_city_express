// node tests/planner.test.js  (тестові дані умовні, лише для перевірки логіки)
const assert = require("assert");
const K = require("../planner.js");

assert.strictEqual(K.STATIONS.length, 20);
const r = K.route("Святошин", "Берестейська");
assert.deepStrictEqual(r.forward, ["Святошин", "Берестейська"]);
assert.strictEqual(r.backward.length, 20);            // повне коло у зворотному напрямку
assert.strictEqual(r.backward[1], "Борщагівка");
assert.strictEqual(K.route("Дарниця", "Дарниця"), null);
const wrap = K.route("Борщагівка", "Святошин");        // перехід через кінець списку
assert.deepStrictEqual(wrap.forward, ["Борщагівка", "Святошин"]);

const sched = { trains: [
  { code: "T1", stops: [{ s: "Святошин", t: "10:00" }, { s: "Берестейська", t: "10:05" }, { s: "Сирець", t: "10:10" }] },
  { code: "T2", stops: [{ s: "Святошин", t: "09:00" }, { s: "Берестейська", t: "09:05" }] },
  { code: "T3", days: [6, 7], stops: [{ s: "Святошин", t: "11:00" }, { s: "Берестейська", t: "11:05" }] },
  { code: "T4", stops: [{ s: "Сирець", t: "10:30" }, { s: "Святошин", t: "10:40" }] },
  { code: "T5", stops: [{ s: "Святошин", t: "23:55" }, { s: "Берестейська", t: "00:03" }] },
]};
let res = K.nextTrains(sched, "Святошин", "Берестейська", 9 * 60 + 30, 2, 6);
assert.deepStrictEqual(res.map((x) => x.code), ["T1", "T5"]); // T2 вже поїхав, T3 лише вихідні
assert.strictEqual(res[0].dur, 5);
assert.strictEqual(res[1].dur, 8);                            // через північ
res = K.nextTrains(sched, "Берестейська", "Святошин", 0, 2, 6);
assert.strictEqual(res.length, 0);                            // у T1–T5 немає такого порядку
res = K.nextTrains(sched, "Святошин", "Берестейська", 0, 7, 6);
assert.ok(res.some((x) => x.code === "T3"));                  // у вихідні T3 є
console.log("planner OK");
