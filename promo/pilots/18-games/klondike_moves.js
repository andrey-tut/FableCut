(() => {
  const R = { A: 1, J: 11, Q: 12, K: 13 };
  const rank = (t) => { const m = t.match(/^(10|[2-9AJQK])/); return m ? (R[m[1]] || +m[1]) : 0; };
  const cards = [...document.querySelectorAll('.cd')].map((e) => ({ e, p: e.dataset.p, i: +e.dataset.i,
    down: e.classList.contains('down'), red: e.classList.contains('r'), rk: rank(e.textContent.trim()) }));
  const piles = {};
  cards.forEach((c) => (piles[c.p] = piles[c.p] || []).push(c));
  Object.values(piles).forEach((a) => a.sort((x, y) => x.i - y.i));
  const top = (k) => { const a = piles[k] || []; return a[a.length - 1]; };
  const box = (e) => e.getBoundingClientRect();
  const moves = [];
  for (let s = 0; s < 7; s++) {
    const a = piles['t' + s] || [];
    a.forEach((c, idx) => {
      if (c.down) return;
      const single = idx === a.length - 1, reveal = idx > 0 && a[idx - 1].down;
      for (let d = 0; d < 7; d++) {
        if (d === s) continue;
        const t = top('t' + d);
        if (t && !t.down && t.red !== c.red && t.rk === c.rk + 1)
          moves.push({ c, dst: t.e, score: (reveal ? 4 : 0) + (single ? 2 : 0) + (c.rk > 2 ? 1 : 0) });
      }
      if (single && c.rk === 1) {
        const f = document.querySelector('.slot[data-p="f0"]');
        moves.push({ c, dst: f, score: 3, found: true });
      }
    });
  }
  if (window.__count) return moves.length;
  moves.sort((x, y) => y.score - x.score);
  const m = moves[0];
  if (!m) return null;
  const b = box(m.c.e), t = box(m.dst);
  const grabY = b.y + Math.min(16, b.height / 2);
  return [b.x + b.width / 2, grabY, t.x + t.width / 2, m.found ? t.y + 16 : t.y + 16 + 28];
})()
