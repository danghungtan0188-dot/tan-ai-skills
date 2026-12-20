/* Vat trang tri di kem chu (12 vat), ve hoan toan bang SVG trong code, khong dung hinh ngoai.
   Moi vat: q = mau quang, ve(id) = noi dung SVG khung 200x200, dong(tl, g, t, D) = vao + chuyen dong lap trong thoi luong D.
   Chuyen dong lap luon dem huu han (repeat tinh tu D) de render tat dinh. bo_chu.py chen file nay vao index.html. */
const VAT = (() => {
  const doc = (id, ds) => `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1">${ds.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join("")}</linearGradient>`;
  const ngang = (id, ds) => `<linearGradient id="${id}" x1="0" y1="0" x2="1" y2="0">${ds.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join("")}</linearGradient>`;
  const tron = (id, ds, cx = .4, cy = .35) => `<radialGradient id="${id}" cx="${cx}" cy="${cy}" r=".75">${ds.map(([o, c]) => `<stop offset="${o}" stop-color="${c}"/>`).join("")}</radialGradient>`;
  const VANG = [[0, "#fff6c2"], [.35, "#ffd84a"], [.7, "#e09a10"], [1, "#8a5200"]];
  const lap = (D, t, chu) => Math.max(0, Math.floor((D - t - .5) / chu) - 1);
  // lap lanh: ngoi sao 4 canh nho, de nhay sang trong luc giu
  const sao4 = (x, y, r, c = "#fff") => `<path class="ll" d="M${x} ${y - r} Q${x + r * .18} ${y - r * .18} ${x + r} ${y} Q${x + r * .18} ${y + r * .18} ${x} ${y + r} Q${x - r * .18} ${y + r * .18} ${x - r} ${y} Q${x - r * .18} ${y - r * .18} ${x} ${y - r} Z" fill="${c}"/>`;
  const lapLanh = (tl, g, t, D) => g.querySelectorAll(".ll").forEach((s, i) => {
    gsap.set(s, { transformOrigin: "50% 50%", scale: 0 });
    tl.to(s, { scale: 1, rotation: 90, duration: .35, ease: "power2.out", repeat: 1 + 2 * lap(D, t, 1.6), yoyo: true, repeatDelay: .45 }, t + .5 + i * .4);
  });

  return {
    "chia-khoa": {
      q: "#c86bff",
      ve: (id) => {
        const k = (goc, mau) => `<g transform="rotate(${goc} 46 100)"><circle cx="46" cy="100" r="25" fill="none" stroke="${mau}" stroke-width="9"/><circle cx="46" cy="100" r="25" fill="none" stroke="#fff" stroke-width="2.5" opacity=".85"/>
          <path d="M71 100 H182 M180 100 V124 M160 100 V118 M142 100 V126" fill="none" stroke="${mau}" stroke-width="9" stroke-linecap="round"/><path d="M71 100 H182" stroke="#fff" stroke-width="2.5" stroke-linecap="round" opacity=".85"/></g>`;
        return `<g class="cum">${k(-28, "#4fe0ff")}${k(26, "#ff5fc8")}${k(0, "#b27bff")}</g>`;
      },
      dong: (tl, g, t, D) => {
        const c = g.querySelector(".cum");
        tl.fromTo(c, { rotation: -70, scale: .2, opacity: 0, svgOrigin: "46 100" }, { rotation: 0, scale: 1, opacity: 1, duration: .75, ease: "back.out(1.7)" }, t);
        tl.to(c, { rotation: 7, duration: .9, ease: "sine.inOut", repeat: 1 + 2 * lap(D, t + .75, 1.8), yoyo: true, svgOrigin: "46 100" }, t + .75);
      },
    },
    "vuong-mien": {
      q: "#ffc21f",
      ve: (id) => `<defs>${doc(id + "v", VANG)}${doc(id + "d", [[0, "#ffd45a"], [1, "#7a4600"]])}${tron(id + "n", [[0, "#ffffff"], [.6, "#f3ecdf"], [1, "#b9a68a"]])}</defs>
        <g class="mien"><path d="M30 150 L20 70 L62 110 L100 46 L138 110 L180 70 L170 150 Z" fill="url(#${id}v)" stroke="#7a4a00" stroke-width="3" stroke-linejoin="round"/>
        <path d="M100 46 L62 110 L30 150 L50 150 L72 116 Z" fill="#fff" opacity=".28"/>
        <rect x="28" y="140" width="144" height="28" rx="7" fill="url(#${id}d)" stroke="#6a3c00" stroke-width="2.5"/>
        <circle cx="20" cy="68" r="10" fill="url(#${id}n)"/><circle cx="100" cy="44" r="11" fill="url(#${id}n)"/><circle cx="180" cy="68" r="10" fill="url(#${id}n)"/>
        <ellipse cx="100" cy="154" rx="11" ry="8" fill="#e0182d" stroke="#fff6" stroke-width="2"/><circle cx="62" cy="154" r="6.5" fill="#2f8dff"/><circle cx="138" cy="154" r="6.5" fill="#2f8dff"/>
        ${sao4(150, 66, 16)}${sao4(58, 82, 11)}</g>`,
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".mien"), { y: -150, rotation: -18, opacity: 0, svgOrigin: "100 150" }, { y: 0, rotation: 0, opacity: 1, duration: .8, ease: "bounce.out" }, t);
        lapLanh(tl, g, t + .3, D);
      },
    },
    "buom": {
      q: "#d78bff",
      ve: (id) => {
        const canh = `<path d="M100 98 C126 34 194 26 188 76 C184 102 142 106 100 100 Z" fill="url(#${id}c)" stroke="#fff" stroke-width="2"/>
          <path d="M100 104 C142 110 172 132 152 162 C136 182 110 152 100 108 Z" fill="url(#${id}c)" stroke="#fff" stroke-width="2" opacity=".92"/>
          <path d="M112 92 C140 60 170 56 176 76" fill="none" stroke="#fff" stroke-width="2" opacity=".6"/>`;
        return `<defs>${tron(id + "c", [[0, "#ffffff"], [.35, "#f1d9ff"], [.7, "#b07cff"], [1, "#ff74d4"]], .2, .5)}</defs>
          <g class="bay"><g class="cp">${canh}</g><g transform="translate(200 0) scale(-1 1)"><g class="ct">${canh}</g></g>
          <ellipse cx="100" cy="104" rx="5" ry="34" fill="#3b2a5a"/><path d="M98 72 Q88 44 76 38 M102 72 Q112 44 124 38" fill="none" stroke="#3b2a5a" stroke-width="3" stroke-linecap="round"/></g>`;
      },
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".bay"), { x: 160, y: 90, rotation: 25, opacity: 0, svgOrigin: "100 100" }, { x: 0, y: 0, rotation: 0, opacity: 1, duration: 1, ease: "power2.out" }, t);
        const n = 1 + 2 * Math.max(0, Math.floor((D - t - .4) / .36) - 1);
        g.querySelectorAll(".cp, .ct").forEach((c) => tl.fromTo(c, { scaleX: 1, svgOrigin: "100 100" }, { scaleX: .3, duration: .18, ease: "sine.inOut", repeat: n, yoyo: true, svgOrigin: "100 100" }, t));
      },
    },
    "sao": {
      q: "#8f5bff",
      ve: () => {
        const dinh = [[100, 8], [192, 100], [100, 192], [8, 100]], trong = [[124, 76], [124, 124], [76, 124], [76, 76]];
        let s = "";
        dinh.forEach(([x, y], i) => {
          const a = trong[(i + 3) % 4], b = trong[i];
          s += `<path d="M100 100 L${a[0]} ${a[1]} L${x} ${y} Z" fill="${i % 2 ? "#5a22c8" : "#e2c6ff"}"/><path d="M100 100 L${x} ${y} L${b[0]} ${b[1]} Z" fill="${i % 2 ? "#b58bff" : "#7a3cf0"}"/>`;
        });
        return `<g class="xoay">${s}<path d="M100 8 L124 76 L192 100 L124 124 L100 192 L76 124 L8 100 L76 76 Z" fill="none" stroke="#fff" stroke-width="2" opacity=".7"/></g>`;
      },
      dong: (tl, g, t, D) => {
        const x = g.querySelector(".xoay");
        tl.fromTo(x, { rotation: -200, scale: 0, opacity: 0, svgOrigin: "100 100" }, { rotation: 0, scale: 1, opacity: 1, duration: .8, ease: "back.out(1.6)" }, t);
        tl.to(x, { rotation: 30, duration: Math.max(.5, D - t - 1.4), ease: "none", svgOrigin: "100 100" }, t + .8);
      },
    },
    "co-vua": {
      q: "#ffffff",
      ve: (id) => `<defs>${ngang(id + "m", [[0, "#7d838e"], [.38, "#ffffff"], [.65, "#dde1e8"], [1, "#6f7580"]])}${doc(id + "v", VANG)}</defs>
        <g class="quan"><path d="M48 188 H152 Q152 168 138 163 H62 Q48 168 48 188 Z" fill="url(#${id}m)" stroke="#4a4f58" stroke-width="2"/>
        <rect x="58" y="148" width="84" height="16" rx="7" fill="url(#${id}m)" stroke="#4a4f58" stroke-width="2"/>
        <path d="M70 149 Q80 112 84 84 H116 Q120 112 130 149 Z" fill="url(#${id}m)" stroke="#4a4f58" stroke-width="2"/>
        <rect x="72" y="72" width="56" height="13" rx="6" fill="url(#${id}m)" stroke="#4a4f58" stroke-width="2"/>
        <path d="M78 72 Q70 44 100 38 Q130 44 122 72 Z" fill="url(#${id}m)" stroke="#4a4f58" stroke-width="2"/>
        <path d="M94 8 H106 V18 H116 V30 H106 V40 H94 V30 H84 V18 H94 Z" fill="url(#${id}v)" stroke="#7a4a00" stroke-width="2"/>${sao4(132, 22, 12)}</g>`,
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".quan"), { y: 70, opacity: 0, scale: .9, svgOrigin: "100 188" }, { y: 0, opacity: 1, scale: 1, duration: .7, ease: "expo.out" }, t);
        lapLanh(tl, g, t + .2, D);
      },
    },
    "mat": {
      q: "#b6ff3a",
      ve: (id) => `<defs>${tron(id + "t", [[0, "#ffffff"], [.7, "#eef1f5"], [1, "#9aa3b2"]], .5, .45)}${tron(id + "i", [[0, "#f6ffb0"], [.5, "#b6e01a"], [1, "#3f6a00"]], .45, .4)}</defs>
        <g class="mo"><path d="M8 100 Q100 18 192 100 Q100 182 8 100 Z" fill="url(#${id}t)" stroke="#2a2f38" stroke-width="5"/>
        <g class="tron"><circle cx="100" cy="100" r="40" fill="url(#${id}i)"/><circle cx="100" cy="100" r="16" fill="#0b0d10"/><circle cx="113" cy="87" r="8" fill="#fff"/></g>
        <path d="M8 100 Q100 18 192 100" fill="none" stroke="#2a2f38" stroke-width="9" stroke-linecap="round"/></g>`,
      dong: (tl, g, t, D) => {
        const m = g.querySelector(".mo"), c = g.querySelector(".tron");
        tl.fromTo(m, { scaleY: 0, opacity: 0, svgOrigin: "100 100" }, { scaleY: 1, opacity: 1, duration: .5, ease: "back.out(2)" }, t);
        tl.fromTo(c, { x: -22 }, { x: 16, duration: .7, ease: "power2.inOut" }, t + .6);
        for (let k = t + 1.6; k < D - 1; k += 1.8) tl.to(m, { scaleY: .08, duration: .09, ease: "power2.in", repeat: 1, yoyo: true, svgOrigin: "100 100" }, k);
      },
    },
    "tien": {
      q: "#7dff7a",
      ve: (id) => {
        let s = `<defs>${doc(id + "t", [[0, "#f0f8e0"], [.5, "#b9d99a"], [1, "#6f9c55"]])}</defs>`;
        [-44, -22, 0, 22, 44].forEach((a, i) => {
          s += `<g class="to" data-goc="${a}"><rect x="72" y="40" width="56" height="140" rx="6" fill="url(#${id}t)" stroke="#3d6a2c" stroke-width="2.5"/>
            <rect x="79" y="48" width="42" height="124" rx="4" fill="none" stroke="#4f8a3a" stroke-width="2"/>
            <ellipse cx="100" cy="110" rx="13" ry="20" fill="#d9ecc6" stroke="#4f8a3a" stroke-width="2"/><circle cx="100" cy="64" r="5" fill="#4f8a3a"/><circle cx="100" cy="156" r="5" fill="#4f8a3a"/></g>`;
          if (i === 4) s += sao4(150, 34, 12);
        });
        return s;
      },
      dong: (tl, g, t, D) => {
        const to = [...g.querySelectorAll(".to")];
        to.forEach((e) => gsap.set(e, { svgOrigin: "100 178" }));
        tl.fromTo(to, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: .3, ease: "power2.out" }, t);
        to.forEach((e, i) => tl.fromTo(e, { rotation: 0 }, { rotation: Number(e.dataset.goc), duration: .6, ease: "back.out(1.8)", svgOrigin: "100 178" }, t + .2 + i * .04));
        lapLanh(tl, g, t + .4, D);
      },
    },
    "dong-ho": {
      q: "#5ff7d8",
      ve: () => {
        let v = "";
        for (let i = 0; i < 12; i++) v += `<line x1="100" y1="${i % 3 ? 42 : 38}" x2="100" y2="52" stroke="#fff" stroke-width="${i % 3 ? 4 : 7}" stroke-linecap="round" transform="rotate(${i * 30} 100 100)"/>`;
        return `<g class="mat-dh"><circle cx="100" cy="100" r="74" fill="rgba(255,255,255,.06)" stroke="#fff" stroke-width="13"/>${v}
          <line class="kg" x1="100" y1="100" x2="100" y2="62" stroke="#5ff7d8" stroke-width="9" stroke-linecap="round"/>
          <line class="kp" x1="100" y1="100" x2="146" y2="100" stroke="#5ff7d8" stroke-width="6" stroke-linecap="round"/><circle cx="100" cy="100" r="8" fill="#fff"/></g>`;
      },
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".mat-dh"), { scale: 0, rotation: -90, opacity: 0, svgOrigin: "100 100" }, { scale: 1, rotation: 0, opacity: 1, duration: .6, ease: "back.out(1.8)" }, t);
        tl.fromTo(g.querySelector(".kp"), { rotation: -120 }, { rotation: 600, duration: D - t - .4, ease: "power1.inOut", svgOrigin: "100 100" }, t);
        tl.fromTo(g.querySelector(".kg"), { rotation: -30 }, { rotation: 30, duration: D - t - .4, ease: "power1.inOut", svgOrigin: "100 100" }, t);
      },
    },
    "cup": {
      q: "#ffc21f",
      ve: (id) => `<defs>${doc(id + "v", VANG)}${ngang(id + "s", [[0, "#8a5200"], [.4, "#ffe58a"], [1, "#9a6000"]])}</defs>
        <g class="cup"><path d="M60 52 Q26 52 30 80 Q34 104 64 104" fill="none" stroke="url(#${id}s)" stroke-width="10" stroke-linecap="round"/>
        <path d="M140 52 Q174 52 170 80 Q166 104 136 104" fill="none" stroke="url(#${id}s)" stroke-width="10" stroke-linecap="round"/>
        <path d="M56 36 H144 V82 Q144 134 100 138 Q56 134 56 82 Z" fill="url(#${id}s)" stroke="#7a4a00" stroke-width="3"/>
        <path d="M66 44 H86 V88 Q86 118 100 128 Q68 120 66 84 Z" fill="#fff" opacity=".3"/>
        <rect x="91" y="136" width="18" height="22" fill="url(#${id}v)"/><path d="M66 158 H134 L142 184 H58 Z" fill="url(#${id}v)" stroke="#7a4a00" stroke-width="3"/>
        <path d="M100 62 L106 78 L123 78 L109 88 L114 104 L100 94 L86 104 L91 88 L77 78 L94 78 Z" fill="#fff6d0"/>${sao4(158, 34, 14)}${sao4(40, 140, 10)}</g>`,
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".cup"), { scale: 0, rotation: -25, opacity: 0, svgOrigin: "100 184" }, { scale: 1, rotation: 0, opacity: 1, duration: .9, ease: "elastic.out(1, .55)" }, t);
        lapLanh(tl, g, t + .3, D);
      },
    },
    "ten-lua": {
      q: "#ff9a2a",
      ve: (id) => `<defs>${ngang(id + "b", [[0, "#9aa3b2"], [.4, "#ffffff"], [1, "#8b95a5"]])}${doc(id + "l", [[0, "#fff6a0"], [.5, "#ffab1f"], [1, "#ff3d00"]])}</defs>
        <g class="bay" transform="rotate(38 100 100)"><path class="lua" d="M82 132 Q100 196 118 132 Z" fill="url(#${id}l)"/>
        <path d="M68 104 L44 146 L70 136 Z M132 104 L156 146 L130 136 Z" fill="#e0242f" stroke="#7a0a10" stroke-width="2"/>
        <path d="M100 14 Q138 46 134 126 H66 Q62 46 100 14 Z" fill="url(#${id}b)" stroke="#4a5160" stroke-width="2.5"/>
        <path d="M100 14 Q120 30 128 56 H72 Q80 30 100 14 Z" fill="#e0242f"/>
        <circle cx="100" cy="80" r="15" fill="#2f8dff" stroke="#fff" stroke-width="4"/><rect x="80" y="124" width="40" height="10" rx="3" fill="#4a5160"/></g>`,
      dong: (tl, g, t, D) => {
        const b = g.querySelector(".bay"), l = g.querySelector(".lua");
        tl.fromTo(b, { x: -150, y: 150, opacity: 0 }, { x: 0, y: 0, opacity: 1, duration: .8, ease: "power3.out" }, t);
        tl.fromTo(l, { scaleY: .6, svgOrigin: "100 132" }, { scaleY: 1.15, duration: .12, ease: "none", repeat: 1 + 2 * lap(D, t, .24), yoyo: true, svgOrigin: "100 132" }, t);
      },
    },
    "tim": {
      q: "#ff3d6a",
      ve: (id) => `<defs>${tron(id + "t", [[0, "#ffd6de"], [.45, "#ff3355"], [1, "#9a0018"]], .35, .3)}</defs>
        <g class="tim"><path d="M100 172 C40 132 14 96 30 62 C46 28 86 30 100 60 C114 30 154 28 170 62 C186 96 160 132 100 172 Z" fill="url(#${id}t)" stroke="#fff" stroke-width="3"/>
        <ellipse cx="62" cy="68" rx="18" ry="10" fill="#fff" opacity=".6" transform="rotate(-35 62 68)"/>${sao4(160, 36, 13)}</g>`,
      dong: (tl, g, t, D) => {
        const h = g.querySelector(".tim");
        tl.fromTo(h, { scale: 0, opacity: 0, svgOrigin: "100 110" }, { scale: 1, opacity: 1, duration: .6, ease: "back.out(2.4)" }, t);
        for (let k = t + 1; k < D - .9; k += 1.1) tl.to(h, { scale: 1.12, duration: .14, ease: "power2.out", repeat: 3, yoyo: true, svgOrigin: "100 110" }, k);
        lapLanh(tl, g, t + .2, D);
      },
    },
    "loa": {
      q: "#ff8a1f",
      ve: (id) => `<defs>${doc(id + "l", [[0, "#ffb15a"], [.5, "#f0600f"], [1, "#a83f04"]])}</defs>
        <g class="loa"><rect x="36" y="78" width="28" height="44" rx="7" fill="#3a3f48"/><path d="M62 80 L148 40 V160 L62 120 Z" fill="url(#${id}l)" stroke="#6a2a00" stroke-width="3" stroke-linejoin="round"/>
        <ellipse cx="148" cy="100" rx="13" ry="60" fill="#ffd2a0" stroke="#6a2a00" stroke-width="3"/><path d="M74 120 L86 156 H104 L96 124" fill="#3a3f48"/>
        <path class="song" d="M170 72 Q186 100 170 128" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>
        <path class="song" d="M184 56 Q208 100 184 144" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/></g>`,
      dong: (tl, g, t, D) => {
        tl.fromTo(g.querySelector(".loa"), { scale: 0, rotation: -30, opacity: 0, svgOrigin: "62 100" }, { scale: 1, rotation: 0, opacity: 1, duration: .6, ease: "back.out(2)" }, t);
        g.querySelectorAll(".song").forEach((s, i) => tl.fromTo(s, { opacity: 0, x: -10 }, { opacity: 1, x: 6, duration: .4, ease: "sine.out", repeat: 1 + 2 * lap(D, t, .8), yoyo: true }, t + .5 + i * .2));
      },
    },
  };
})();
