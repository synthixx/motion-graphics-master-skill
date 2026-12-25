// "Barish", 15 s. So far: the lane shot (5.25-7.50 of the spec), alone. The other shots join it one by one.
import { Plate } from '/lib/film.js';
const lane = new Plate('/plates/lane');
export default { w: 1080, h: 1920, fps: 30, dur: 2.3, marks: [0, .5, 1, 1.5, 2.1], plates: [lane], async load() { await lane.load(); }, prepare: (t) => lane.ready(t), draw(g, t) { lane.draw(g, t, 1080, 1920); } };
