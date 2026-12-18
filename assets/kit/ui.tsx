// ui.tsx — real-fidelity app chrome (V11 M1-B). Every part fills its parent box (width/height 100 %), so it drops
// straight into a SharedElement state; sizes derive from `u` (short side of the frame). Real content only: no grey
// placeholder bars, no lorem. Style per brand with props; logos come from logo.py, never redrawn.
import React from 'react';

const UI_FONT = '-apple-system, "SF Pro Text", Inter, "Segoe UI", Arial, sans-serif';
const fill: React.CSSProperties = { position: 'absolute', inset: 0, boxSizing: 'border-box', fontFamily: UI_FONT };
const ink = (dark: boolean) => (dark ? '#F4F4F6' : '#1C1C1F');
const mute = (dark: boolean) => (dark ? '#9B9BA3' : '#7A7A82');
const initial = (name: string) => Array.from(name.trim())[0]?.toUpperCase() ?? '?';

/** rounded-square app icon (glass highlight + soft depth); put a logo.py mark or a glyph inside */
export const AppIcon: React.FC<{ u: number; bg: string; children?: React.ReactNode }> = ({ u, bg, children }) => (
  <div style={{ ...fill, borderRadius: '23%', background: bg, display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden',
    boxShadow: `inset 0 ${u * 0.002}px 0 rgba(255,255,255,0.45), inset 0 -${u * 0.004}px ${u * 0.01}px rgba(0,0,0,0.12)` }}>
    <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(255,255,255,0.22), rgba(255,255,255,0) 55%)' }} />
    <div style={{ position: 'relative', width: '62%', height: '62%', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{children}</div>
  </div>
);

/** desktop window: traffic lights, centred title, optional sidebar; children are the window content */
export const Window: React.FC<{ u: number; title: string; theme?: 'light' | 'dark'; sidebar?: React.ReactNode; children?: React.ReactNode }> = ({
  u, title, theme = 'light', sidebar, children,
}) => {
  const dark = theme === 'dark';
  const bar = u * 0.05;
  return (
    <div style={{ ...fill, borderRadius: u * 0.022, overflow: 'hidden', background: dark ? '#1E1F22' : '#FFFFFF', color: ink(dark),
      border: `1px solid ${dark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)'}` }}>
      <div style={{ height: bar, display: 'flex', alignItems: 'center', padding: `0 ${u * 0.018}px`, gap: u * 0.009, position: 'relative',
        background: dark ? '#2A2B2F' : '#F4F4F6', borderBottom: `1px solid ${dark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)'}` }}>
        {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <span key={c} style={{ width: u * 0.012, height: u * 0.012, borderRadius: '50%', background: c }} />)}
        <span style={{ position: 'absolute', left: 0, right: 0, textAlign: 'center', fontSize: u * 0.021, fontWeight: 600, color: mute(dark) }}>{title}</span>
      </div>
      <div style={{ position: 'absolute', top: bar, left: 0, right: 0, bottom: 0, display: 'flex' }}>
        {sidebar ? <div style={{ width: '28%', padding: u * 0.02, boxSizing: 'border-box', background: dark ? '#232428' : '#F7F7F9',
          borderRight: `1px solid ${dark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)'}`, fontSize: u * 0.02, color: mute(dark) }}>{sidebar}</div> : null}
        <div style={{ flex: 1, position: 'relative', padding: u * 0.025, boxSizing: 'border-box', overflow: 'hidden' }}>{children}</div>
      </div>
    </div>
  );
};

/** message input: real placeholder or typed text, attachment row, send button */
export const Composer: React.FC<{ u: number; placeholder: string; text?: React.ReactNode; dir?: 'ltr' | 'rtl'; accent: string }> = ({
  u, placeholder, text, dir = 'ltr', accent,
}) => (
  <div dir={dir} style={{ ...fill, borderRadius: u * 0.028, background: '#FFFFFF', border: '1px solid rgba(0,0,0,0.1)', display: 'flex',
    alignItems: 'center', gap: u * 0.02, padding: `0 ${u * 0.022}px`, fontSize: u * 0.03, color: text ? '#1C1C1F' : '#9A9AA2' }}>
    <span style={{ fontSize: u * 0.034, color: '#9A9AA2', fontWeight: 300 }}>+</span>
    <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{text ?? placeholder}</span>
    <span style={{ width: u * 0.062, height: u * 0.05, borderRadius: u * 0.012, background: accent, display: 'flex', alignItems: 'center',
      justifyContent: 'center' }}>
      <svg width={u * 0.026} height={u * 0.026} viewBox="0 0 24 24" fill="#fff"><path d="M3 20.5 21 12 3 3.5l2.6 7.1L14 12l-8.4 1.4z" /></svg>
    </span>
  </div>
);

/** chat message: avatar initial, name, time, text; `mine` = right-aligned filled bubble */
export const MessageBubble: React.FC<{ u: number; name: string; text: string; time?: string; avatar?: string; mine?: boolean; dir?: 'ltr' | 'rtl'; accent: string }> = ({
  u, name, text, time, avatar, mine = false, dir = 'ltr', accent,
}) => (
  <div dir={dir} style={{ ...fill, display: 'flex', gap: u * 0.016, alignItems: 'flex-start', flexDirection: mine ? 'row-reverse' : 'row' }}>
    <div style={{ flex: `0 0 ${u * 0.06}px`, height: u * 0.06, borderRadius: u * 0.016, background: avatar ?? accent, color: '#fff',
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: u * 0.028 }}>{initial(name)}</div>
    <div style={{ minWidth: 0, flex: 1, display: 'flex', flexDirection: 'column', alignItems: mine ? 'flex-end' : 'flex-start', gap: u * 0.006 }}>
      <div style={{ fontSize: u * 0.022, color: '#7A7A82' }}><b style={{ color: '#1C1C1F' }}>{name}</b>{time ? `  ${time}` : ''}</div>
      <div style={{ maxWidth: '100%', padding: `${u * 0.014}px ${u * 0.02}px`, borderRadius: u * 0.022, fontSize: u * 0.028, lineHeight: 1.3,
        background: mine ? accent : '#F1F1F4', color: mine ? '#fff' : '#1C1C1F', overflowWrap: 'anywhere' }}>{text}</div>
    </div>
  </div>
);

/** banner notification (glass): app line, bold title, one-line body */
export const Notification: React.FC<{ u: number; app: string; title: string; body: string; time: string; icon?: React.ReactNode }> = ({
  u, app, title, body, time, icon,
}) => (
  <div style={{ ...fill, borderRadius: u * 0.035, background: 'rgba(250,250,252,0.78)', backdropFilter: 'blur(24px)', display: 'flex',
    alignItems: 'center', gap: u * 0.022, padding: `0 ${u * 0.028}px`, border: '1px solid rgba(255,255,255,0.6)' }}>
    <div style={{ position: 'relative', flex: `0 0 ${u * 0.075}px`, height: u * 0.075 }}>{icon}</div>
    <div style={{ minWidth: 0, flex: 1, color: '#1C1C1F' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: u * 0.02, color: '#6E6E76', textTransform: 'uppercase', letterSpacing: '0.04em' }}>
        <span>{app}</span><span style={{ textTransform: 'none' }}>{time}</span>
      </div>
      <div style={{ fontSize: u * 0.027, fontWeight: 700, marginTop: u * 0.004 }}>{title}</div>
      <div style={{ fontSize: u * 0.026, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{body}</div>
    </div>
  </div>
);

/** search field with magnifier; `query` may be a TypeOn element */
export const SearchBar: React.FC<{ u: number; query?: React.ReactNode; placeholder: string }> = ({ u, query, placeholder }) => (
  <div style={{ ...fill, borderRadius: u * 0.05, background: '#FFFFFF', border: '1px solid rgba(0,0,0,0.08)', display: 'flex', alignItems: 'center',
    gap: u * 0.018, padding: `0 ${u * 0.028}px`, fontSize: u * 0.03, color: query ? '#1C1C1F' : '#9A9AA2' }}>
    <svg width={u * 0.032} height={u * 0.032} viewBox="0 0 24 24" fill="none" stroke="#8A8A92" strokeWidth={2.4} strokeLinecap="round">
      <circle cx="10.5" cy="10.5" r="6.5" /><path d="M15.5 15.5 21 21" />
    </svg>
    <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden' }}>{query ?? placeholder}</span>
  </div>
);

/** glass dock: icons are AppIcon (or logo.py marks) at equal size */
export const Dock: React.FC<{ u: number; icons: React.ReactNode[] }> = ({ u, icons }) => (
  <div style={{ ...fill, borderRadius: u * 0.034, background: 'rgba(255,255,255,0.32)', backdropFilter: 'blur(20px)', border: '1px solid rgba(255,255,255,0.45)',
    display: 'flex', alignItems: 'center', justifyContent: 'space-evenly', padding: `0 ${u * 0.012}px` }}>
    {icons.map((ic, i) => <div key={i} style={{ position: 'relative', width: u * 0.07, height: u * 0.07 }}>{ic}</div>)}
  </div>
);

/** pointer arrow; press 0..1 dips it (pair with Ripple on the press frame).
 *  variant 'mac' = the system arrow; 'brand' = the film's own cursor: a rounded, softer arrow with an accent rim and a
 *  lifted shadow, so a click reads as designed, not screen-recorded. */
export const Cursor: React.FC<{ u: number; press?: number; variant?: 'mac' | 'brand'; accent?: string }> = ({ u, press = 0, variant = 'mac', accent = '#0A84FF' }) =>
  variant === 'brand' ? (
    <svg width={u * 0.05} height={u * 0.058} viewBox="0 0 26 30" style={{ transform: `scale(${(1 - 0.12 * press).toFixed(3)})`, transformOrigin: '4px 4px',
      filter: `drop-shadow(0 ${u * (0.006 - 0.004 * press)}px ${u * (0.009 - 0.004 * press)}px rgba(20,20,40,0.32))`, overflow: 'visible' }}>
      <path d="M4 3.2 C4 2 5.3 1.4 6.2 2.2 L22.6 16.4 C23.6 17.3 23 18.9 21.7 19 L14.6 19.6 L10.4 26.4 C9.7 27.5 8 27.2 7.8 25.9 Z"
        fill="#16161C" stroke={accent} strokeWidth="2.2" strokeLinejoin="round" />
      <path d="M6.6 5.6 L19 16.4" stroke="rgba(255,255,255,0.22)" strokeWidth="1.4" strokeLinecap="round" />
    </svg>
  ) : (
    <svg width={u * 0.04} height={u * 0.055} viewBox="0 0 16 22" style={{ transform: `scale(${(1 - 0.18 * press).toFixed(3)})`, transformOrigin: '2px 2px',
      filter: `drop-shadow(0 ${u * 0.003}px ${u * 0.005}px rgba(0,0,0,0.35))` }}>
      <path d="M1.5 1.5 L1.5 17 L5.6 13.2 L8.4 19.6 L11.2 18.4 L8.5 12.1 L14 12.1 Z" fill="#111" stroke="#fff" strokeWidth="1.4" strokeLinejoin="round" />
    </svg>
  );

/** cursor keys: [frame, x, y, click?]. A click key presses on that frame. */
export type CursorKey = [number, number, number, boolean?];
const inout = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
/** where the cursor is at frame f: eased legs that bow sideways (a hand moves on an arc, never a ruler line);
 *  press rises over 3 frames into a click key and releases over 6 */
export const cursorAt = (f: number, K: CursorKey[]): { x: number; y: number; press: number } => {
  let press = 0;
  for (const [kf, , , click] of K) {
    if (!click) continue;
    const d = f - kf;
    if (d >= -3 && d <= 0) press = Math.max(press, 1 + d / 3);
    else if (d > 0 && d < 6) press = Math.max(press, 1 - d / 6);
  }
  if (f <= K[0][0]) return { x: K[0][1], y: K[0][2], press };
  const last = K[K.length - 1];
  if (f >= last[0]) return { x: last[1], y: last[2], press };
  let i = 0;
  while (f >= K[i + 1][0]) i++;
  const [f0, x0, y0] = K[i], [f1, x1, y1] = K[i + 1];
  const t = inout((f - f0) / Math.max(1, f1 - f0));
  const dx = x1 - x0, dy = y1 - y0, bow = Math.sin(Math.PI * t) * 0.14; // 14 % of the leg, to the leg's left
  return { x: x0 + dx * t - dy * bow, y: y0 + dy * t + dx * bow, press };
};

/** context menu (share sheet style): icon dot + label rows; `selected` row fills with the accent */
export const ContextMenu: React.FC<{ u: number; items: string[]; selected?: number; accent: string; icons?: string[] }> = ({ u, items, selected = -1, accent, icons }) => (
  <div style={{ ...fill, borderRadius: u * 0.018, background: 'rgba(246,246,248,0.86)', backdropFilter: 'blur(26px)', padding: u * 0.008,
    border: '1px solid rgba(0,0,0,0.08)', boxShadow: `0 ${u * 0.02}px ${u * 0.05}px rgba(0,0,0,0.18)` }}>
    {items.map((it, i) => (
      <div key={it} style={{ display: 'flex', alignItems: 'center', gap: u * 0.012, height: u * 0.045, padding: `0 ${u * 0.012}px`,
        borderRadius: u * 0.01, background: i === selected ? accent : 'transparent', color: i === selected ? '#fff' : '#1C1C1F', fontSize: u * 0.024 }}>
        <span style={{ width: u * 0.026, height: u * 0.026, borderRadius: u * 0.007, background: icons?.[i] ?? (i === selected ? 'rgba(255,255,255,0.9)' : '#C9C9CF') }} />
        {it}
      </div>
    ))}
  </div>
);

/** marker highlight behind a word; t 0..1 sweeps it left to right */
export const Highlight: React.FC<{ t: number; color: string; children: React.ReactNode }> = ({ t, color, children }) => (
  <span style={{ position: 'relative', display: 'inline-block' }}>
    <span style={{ position: 'absolute', left: '-0.06em', right: '-0.06em', top: '0.1em', bottom: '0.02em', background: color, borderRadius: '0.08em',
      transform: `scaleX(${Math.max(0, Math.min(1, t)).toFixed(3)})`, transformOrigin: '0 50%' }} />
    <span style={{ position: 'relative' }}>{children}</span>
  </span>
);

/* ---------- selfcheck: markup assertions, run in Node with react-dom/server (tests/remotion-worlds-smoke/selfcheck.mjs) ---------- */
export const uiSelfcheck = (render: (el: React.ReactElement) => string): void => {
  const ok = (cond: boolean, msg: string) => { if (!cond) throw new Error('ui selfcheck: ' + msg); };
  const bubble = render(<MessageBubble u={1080} name="Mia" text="Ready to ship?" accent="#2F6F5E" />);
  ok(bubble.includes('Ready to ship?') && bubble.includes('Mia'), 'bubble shows its real name and text');
  ok(render(<MessageBubble u={1080} name="علی" text="سلامِ" dir="rtl" accent="#2F6F5E" />).includes('dir="rtl"'), 'bubble passes rtl through');
  ok(render(<Window u={1080} title="#launch"><span>x</span></Window>).includes('#launch'), 'window shows its title');
  const note = render(<Notification u={1080} app="Slack" title="Mia" body="Ready to ship?" time="now" />);
  ok(note.includes('Mia') && note.includes('Ready to ship?') && note.includes('Slack'), 'notification shows app, title, body');
  ok(render(<Composer u={1080} placeholder="Message #launch" accent="#2F6F5E" />).includes('Message #launch'), 'composer shows placeholder');
  ok(render(<SearchBar u={1080} query="night swim" placeholder="Search" />).includes('night swim'), 'search shows the query');
  ok(![bubble, note].some((m) => /lorem/i.test(m)), 'no lorem ipsum');
  // design pass: brand cursor, curved cursor path, context menu, highlighter
  ok(render(<Cursor u={1080} variant="brand" accent="#FF5A36" />).includes('#FF5A36'), 'brand cursor wears its accent rim');
  const K: CursorKey[] = [[0, 100, 100], [30, 500, 100, true], [60, 500, 500]];
  const a = cursorAt(0, K), m = cursorAt(15, K), c = cursorAt(30, K), h = cursorAt(33, K), e = cursorAt(90, K);
  ok(a.x === 100 && a.y === 100 && e.x === 500 && e.y === 500, 'cursor rests on its first and last keys');
  ok(Math.abs(m.y - 100) > 4, 'a straight leg bows into a curve (hand-made path, not a ruler line)');
  ok(c.press > 0.9 && h.press > 0 && h.press < c.press && a.press === 0, 'a click key presses, then releases');
  const menu = render(<ContextMenu u={1080} items={['AirDrop', 'Mail']} selected={0} accent="#0A84FF" />);
  ok(menu.includes('AirDrop') && menu.includes('#0A84FF'), 'menu shows its rows and the selected row in the accent');
  ok(render(<Highlight t={1} color="#FFE066">channel</Highlight>).includes('channel'), 'highlight keeps its word');
};
