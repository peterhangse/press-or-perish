/**
 * POSTER — The newsroom behind the start menu, the same in 2D and 3D.
 * A picture of the 3D room with rain in the window, dust and a lamp that is not quite steady.
 * The 3D pages show it until the real room is ready.
 */

// Glass panes in the pictures, as shares of width and height
const PANES = {
  wide: [[.324, .143, .440, .153, .443, .241, .328, .251], [.447, .154, .545, .160, .546, .234, .448, .241], [.330, .264, .444, .255, .449, .457, .339, .467], [.449, .255, .546, .247, .551, .446, .454, .457]],
  tall: [[0, .326, .089, .327, .094, .376, 0, .377], [.101, .329, .200, .330, .203, .374, .106, .376], [0, .385, .094, .382, .103, .477, 0, .479], [.107, .382, .203, .381, .209, .474, .115, .477]],
};
const LAMP = { wide: [.733, .137], tall: [.566, .316] };

export function start() {
  const box = document.getElementById('poster');
  if (!box || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const canvas = box.querySelector('canvas'), img = box.querySelector('img'), c = canvas.getContext('2d');
  const drops = Array.from({ length: 170 }, () => [Math.random(), Math.random(), .5 + Math.random()]);
  const dust = Array.from({ length: 34 }, () => [Math.random(), Math.random(), Math.random() * 6]);

  const draw = (ms) => {
    if (document.documentElement.classList.contains('i3d')) return; // the real room has taken over
    requestAnimationFrame(draw);
    if (document.hidden || !box.offsetWidth || !img.naturalWidth) return;
    const w = canvas.width = Math.min(1600, box.clientWidth), h = canvas.height = Math.round(w * box.clientHeight / box.clientWidth), t = ms / 1000;
    // Where the picture lies when it covers the window
    const tall = img.naturalHeight > img.naturalWidth, k = Math.max(w / img.naturalWidth, h / img.naturalHeight);
    const W = img.naturalWidth * k, H = img.naturalHeight * k, x0 = (w - W) / 2, y0 = (h - H) / 2, key = tall ? 'tall' : 'wide';

    c.save();
    c.beginPath();
    for (const p of PANES[key]) {
      for (let i = 0; i < 8; i += 2) c[i ? 'lineTo' : 'moveTo'](x0 + p[i] * W, y0 + p[i + 1] * H);
      c.closePath();
    }
    c.clip();
    c.strokeStyle = 'rgba(200,214,240,.36)';
    c.lineWidth = Math.max(1, H / 900);
    c.beginPath();
    const [l, r, u, d] = tall ? [0, .21, .32, .48] : [.32, .555, .14, .47];
    for (const [a, b, v] of drops) {
      const x = x0 + (l + a * (r - l)) * W, y = y0 + (u + ((b + t * v * 1.5) % 1) * (d - u)) * H;
      c.moveTo(x, y);
      c.lineTo(x - H * .002, y + H * .03 * v);
    }
    c.stroke();
    c.restore();

    const [lx, ly] = LAMP[key], X = x0 + lx * W, Y = y0 + ly * H, glow = .17 + .025 * Math.sin(t * 2.1) + (Math.sin(t * .73) > .985 ? -.12 * Math.random() : 0);
    const g = c.createRadialGradient(X, Y, 0, X, Y, H * .5);
    g.addColorStop(0, `rgba(255,214,140,${glow})`);
    g.addColorStop(1, 'rgba(255,190,110,0)');
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);

    c.fillStyle = 'rgba(255,226,176,.5)';
    for (const [a, b, f] of dust) {
      c.beginPath();
      c.arc(((a + Math.sin(t * .1 + f) * .03 + t * .003) % 1) * w, ((b + Math.cos(t * .13 + f) * .04 + 1) % 1) * h, H * (.0008 + f * .0002), 0, 7);
      c.fill();
    }
  };
  requestAnimationFrame(draw);
}
