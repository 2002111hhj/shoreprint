import fs from 'fs'; import assert from 'assert';
const d=JSON.parse(fs.readFileSync(new URL('./data.json',import.meta.url)));
const by=Object.fromEntries(d.scenes.map(s=>[s.date,s]));
assert.equal(d.scenes.length,13);
for(const s of d.scenes){assert(s.tide>-1&&s.tide<3.5);assert(s.r4>=0&&s.r4<=1);assert(fs.existsSync(new URL('./'+s.image,import.meta.url)),s.image)}
const a=by['2023-11-20'],b=by['2024-02-28'];
assert(Math.abs(a.tide-b.tide)<=0.03,'matched tide');
assert(Math.abs((b.r4-a.r4)*100-23.2)<0.15,'r4 +23.2pp');
assert(Math.abs((b.control_marsh-a.control_marsh)*100)<0.2,'control flat');
const t1=by['2023-11-25'],t2=by['2024-06-27'];
assert(Math.abs((t2.r4-t1.r4)*100+15.2)<0.15,'trap -15.2pp');
const html=fs.readFileSync(new URL('./index.html',import.meta.url),'utf8');
assert(!/[\u4e00-\u9fff]/.test(html),'no Chinese');
assert(!/delve|seamless|empower|game-changer/i.test(html),'no hype words');
console.log('ALL TESTS PASS (13 scenes, matched +23.2pp, control flat, trap -15.2pp, EN only)');
