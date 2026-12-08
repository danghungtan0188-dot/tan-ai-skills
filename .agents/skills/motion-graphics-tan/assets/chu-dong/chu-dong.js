// Thu vien chu dong vao / ra / lap (GSAP 3). Thiet ke rieng, hoc theo nhom hieu ung chu thong dung cua app dung video.
// Dung chung cho mau HyperFrames (index.html) va trang xem truoc (xem-truoc.html): render_chu_dong.py chen file nay vao cho danh dau trong the script.
// Luat: khong tween filter; vung cat (clip-path) phai chua dau tieng Viet nho tren/duoi dong (de -60% / -45%); ngau nhien tat dinh (bam theo so thu tu ky tu); tach theo ky tu nhung khong ngat giua mot tu.
// Ten kieu viet tren mot dong `"ten": {` de render_chu_dong.py doc duoc.
const CHU_DONG = (() => {
  const gia = (i, s = 1) => { const x = Math.sin((i + 1) * 12.9898 * s) * 43758.5453; return x - Math.floor(x); };  // 0..1 tat dinh

  function tach(el, chu) {
    el.textContent = "";
    const kyTu = [], tu = [];
    const seg = typeof Intl !== "undefined" && Intl.Segmenter ? new Intl.Segmenter("vi", { granularity: "grapheme" }) : null;
    String(chu).normalize("NFC").split(/(\s+)/).forEach((phan) => {
      if (!phan) return;
      if (/^\s+$/.test(phan)) { el.appendChild(document.createTextNode(" ")); return; }
      const w = document.createElement("span");
      w.className = "cd-tu";
      w.style.display = "inline-block";
      w.style.whiteSpace = "nowrap";
      (seg ? Array.from(seg.segment(phan), (s) => s.segment) : Array.from(phan)).forEach((g) => {
        const c = document.createElement("span");
        c.className = "cd-ky";
        c.style.display = "inline-block";
        c.textContent = g;
        w.appendChild(c);
        kyTu.push(c);
      });
      el.appendChild(w);
      tu.push(w);
    });
    return { kyTu, tu };
  }

  // Moi ham: (tl, p, t0) -> do dai (giay). p = { el, kyTu, tu, co }. Stagger tu dong co lai neu chu dai.
  const gian = (p, toiDa = 0.5, moi = 0.035) => Math.min(moi, toiDa / Math.max(1, p.kyTu.length));
  const VAO = {
    "mo-dan": (tl, p, t) => { tl.fromTo(p.el, { opacity: 0 }, { opacity: 1, duration: 0.6, ease: "power1.out" }, t); return 0.6; },
    "truot-len": (tl, p, t) => { const s = gian(p); tl.fromTo(p.kyTu, { opacity: 0, yPercent: 110 }, { opacity: 1, yPercent: 0, duration: 0.5, ease: "power3.out", stagger: s }, t); return 0.5 + s * p.kyTu.length; },
    "truot-ngang": (tl, p, t) => { tl.fromTo(p.el, { opacity: 0, xPercent: -18 }, { opacity: 1, xPercent: 0, duration: 0.55, ease: "power3.out" }, t); return 0.55; },
    "phong-to": (tl, p, t) => { tl.fromTo(p.el, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.55, ease: "back.out(2)" }, t); return 0.55; },
    "dap": (tl, p, t) => { tl.fromTo(p.el, { opacity: 0, scale: 2.6 }, { opacity: 1, scale: 1, duration: 0.32, ease: "power4.in" }, t).fromTo(p.el, { y: 0 }, { y: 6, duration: 0.05, yoyo: true, repeat: 3, ease: "none" }, t + 0.32); return 0.52; },
    "nay": (tl, p, t) => { const s = gian(p, 0.6, 0.05); tl.fromTo(p.kyTu, { opacity: 0, y: -p.co * 1.2 }, { opacity: 1, y: 0, duration: 0.7, ease: "bounce.out", stagger: s }, t); return 0.7 + s * p.kyTu.length; },
    "go-chu": (tl, p, t) => { const s = Math.min(0.06, 1.2 / Math.max(1, p.kyTu.length)); tl.fromTo(p.kyTu, { opacity: 0 }, { opacity: 1, duration: 0.01, ease: "none", stagger: s }, t); return s * p.kyTu.length; },
    "lat-chu": (tl, p, t) => { const s = gian(p); tl.fromTo(p.kyTu, { opacity: 0, rotationX: -90, transformOrigin: "50% 50% -20px" }, { opacity: 1, rotationX: 0, duration: 0.55, ease: "back.out(1.6)", stagger: s }, t); return 0.55 + s * p.kyTu.length; },
    "gian-chu": (tl, p, t) => { tl.fromTo(p.el, { opacity: 0, letterSpacing: "0.6em" }, { opacity: 1, letterSpacing: "0em", duration: 0.8, ease: "power3.out" }, t); return 0.8; },
    "lo-dien": (tl, p, t) => { const s = 0.09; tl.fromTo(p.tu, { clipPath: "inset(100% -15% -45% -15%)", yPercent: 40 }, { clipPath: "inset(-60% -15% -45% -15%)", yPercent: 0, duration: 0.55, ease: "power3.out", stagger: s }, t); return 0.55 + s * p.tu.length; },
  };
  const RA = {
    "mo-dan-ra": (tl, p, t) => { tl.to(p.el, { opacity: 0, duration: 0.45, ease: "power1.in" }, t); return 0.45; },
    "truot-xuong": (tl, p, t) => { const s = gian(p, 0.3, 0.02); tl.to(p.kyTu, { opacity: 0, yPercent: 110, duration: 0.35, ease: "power2.in", stagger: s }, t); return 0.35 + s * p.kyTu.length; },
    "bay-len": (tl, p, t) => { const s = gian(p, 0.3, 0.025); tl.to(p.kyTu, { opacity: 0, y: -p.co * 0.9, duration: 0.4, ease: "power2.in", stagger: s }, t); return 0.4 + s * p.kyTu.length; },
    "thu-nho": (tl, p, t) => { tl.to(p.el, { opacity: 0, scale: 0.4, duration: 0.4, ease: "back.in(2)" }, t); return 0.4; },
    "xoay-ra": (tl, p, t) => { tl.to(p.el, { opacity: 0, scale: 0.5, rotation: -25, duration: 0.45, ease: "power3.in" }, t); return 0.45; },
    "lat-ra": (tl, p, t) => { const s = gian(p, 0.3, 0.02); tl.to(p.kyTu, { opacity: 0, rotationX: 90, duration: 0.35, ease: "power2.in", stagger: s }, t); return 0.35 + s * p.kyTu.length; },
    "tan-chu": (tl, p, t) => {
      p.kyTu.forEach((c, i) => tl.to(c, { opacity: 0, x: (gia(i) - 0.5) * p.co * 3, y: (gia(i, 2) - 0.5) * p.co * 2.4, rotation: (gia(i, 3) - 0.5) * 120, duration: 0.6, ease: "power2.out" }, t + gia(i, 4) * 0.12));
      return 0.72;
    },
    "xoa-chu": (tl, p, t) => { const s = Math.min(0.04, 0.6 / Math.max(1, p.kyTu.length)); tl.to([...p.kyTu].reverse(), { opacity: 0, duration: 0.01, ease: "none", stagger: s }, t); return s * p.kyTu.length; },
  };
  // Lap: chay tu t den t + d, so lan lap tinh tron (timeline huu han, render tat dinh).
  const lan = (d, chuKy) => Math.max(1, Math.floor(d / chuKy));
  const LAP = {
    "khong": () => {},
    "nhip": (tl, p, t, d) => { const n = lan(d, 0.8); tl.to(p.el, { scale: 1.06, duration: 0.4, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1 }, t); },
    "lac": (tl, p, t, d) => { const n = lan(d, 1.2); for (let i = 0; i < n; i++) tl.to(p.el, { x: 8, duration: 0.05, yoyo: true, repeat: 5, ease: "none" }, t + i * 1.2); },
    "song": (tl, p, t, d) => { const n = lan(d, 1.0); tl.to(p.kyTu, { y: -p.co * 0.12, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1, stagger: { each: 0.06 } }, t); },
    "nhap-nhay": (tl, p, t, d) => { const n = lan(d, 1.6); for (let i = 0; i < n; i++) tl.to(p.el, { opacity: 0.35, duration: 0.06, yoyo: true, repeat: 3, ease: "none" }, t + i * 1.6 + 0.5); },
    "dung-dua": (tl, p, t, d) => { const n = lan(d, 1.6); tl.fromTo(p.el, { rotation: -3 }, { rotation: 3, duration: 0.8, ease: "sine.inOut", yoyo: true, repeat: n * 2 - 1 }, t); },
    "nay-lap": (tl, p, t, d) => { const n = lan(d, 0.9); tl.to(p.el, { y: -p.co * 0.14, duration: 0.45, ease: "power2.out", yoyo: true, repeat: n * 2 - 1 }, t); },
  };

  // Dung timeline cho mot dong chu: vao luc 0, giu (lap), ra truoc khi het D giay. Tra moc thoi gian de dat tieng.
  function dung(tl, el, chu, co, vao, ra, lap, D) {
    const { kyTu, tu } = tach(el, chu);
    const p = { el, kyTu, tu, co };
    const tVao = (VAO[vao] || VAO["mo-dan"])(tl, p, 0.05);
    const thu = gsap.timeline({ paused: true });  // chi de do do dai hieu ung ra, huy ngay (khong dong vao chu that)
    const tRaDai = Math.min(0.9, (RA[ra] || RA["mo-dan-ra"])(thu, p, 0));
    thu.kill();
    const tRa = Math.max(0.05 + tVao + 0.2, D - tRaDai - 0.05);
    (LAP[lap] || LAP["khong"])(tl, p, 0.05 + tVao, Math.max(0, tRa - 0.05 - tVao - 0.05));
    (RA[ra] || RA["mo-dan-ra"])(tl, p, tRa);
    return { vaoXong: 0.05 + tVao, raBatDau: tRa };
  }
  return { tach, VAO, RA, LAP, dung };
})();
