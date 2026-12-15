/*! kg.js v2 - interactive prerequisite knowledge graph engine for Claude inline widgets */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var KATEX = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/";

  var STR = {
    ko: {
      legend: ["기초", "중간 개념", "목표", "아직", "이해함"],
      learn: "이해함",
      why: "왜 중요한가: ",
      rel: "목표와의 관계: ",
      explain: "새 채팅에서 설명 ↗",
      expand: "새 채팅에서 더 펼치기 ↗",
      explainHere: "설명해줘 ↗",
      expandHere: "더 펼쳐줘 ↗",
      graph: " 선수 지식 그래프",
      pExplain: function (t, n) {
        return t + "을(를) 공부하는 중이야. 그 선수 개념인 \"" + n.label + "\"" + (n.full ? " (" + n.full + ")" : "") + " (" + n.sub + ")를 목표 개념과의 연결을 중심으로 자세히 설명해줘. 아스키 그림 예시도 곁들이고, 수식이 있으면 각 항을 underbrace로 설명해줘.";
      },
      pExpand: function (t, n) {
        return "\"" + n.label + "\"" + (n.full ? " (" + n.full + ")" : "") + " 개념의 선수 개념들을 인터랙티브 지식 그래프로 보여줘. (맥락: " + t + " 공부 중)";
      }
    },
    en: {
      legend: ["Foundation", "Intermediate", "Target", "Not yet", "Understood"],
      learn: "Understood",
      why: "Why it matters: ",
      rel: "How it leads to the target: ",
      explain: "Explain in new chat ↗",
      expand: "Expand in new chat ↗",
      explainHere: "Explain this ↗",
      expandHere: "Expand this ↗",
      graph: " prerequisite knowledge graph",
      pExplain: function (t, n) {
        return "I'm studying " + t + ". Explain its prerequisite \"" + n.label + "\"" + (n.full ? " (" + n.full + ")" : "") + " (" + n.sub + ") in depth, focusing on how it connects to the target. Include an ASCII diagram, and if there are formulas, annotate each term with underbrace.";
      },
      pExpand: function (t, n) {
        return "Show the prerequisites of \"" + n.label + "\"" + (n.full ? " (" + n.full + ")" : "") + " as an interactive knowledge graph. (Context: studying " + t + ")";
      }
    }
  };

  var CSS = [
    ".kg-n{cursor:pointer;transition:opacity .2s}",
    ".kg-e{fill:none;stroke:var(--border-strong);stroke-width:1.2;transition:opacity .2s,stroke .2s}",
    ".kg-e.hi{stroke:#1D9E75;stroke-width:2.2}",
    ".kg-dim{opacity:.2}",
    ".kg-ripple{fill:none;stroke:#1D9E75;stroke-width:3;transform-box:fill-box;transform-origin:center;animation:kgrip .7s ease-out forwards}",
    "@keyframes kgrip{from{transform:scale(1);opacity:1}to{transform:scale(1.45);opacity:0}}",
    ".kg-learn{position:relative;display:flex;align-items:center;gap:10px;min-height:48px;padding:0 20px 0 14px;font-size:15px;border-radius:24px;cursor:pointer;user-select:none;border:1px dashed var(--border-strong);background:transparent;color:var(--text-secondary);transition:border .2s,color .2s;flex-shrink:0}",
    ".kg-learn.on{border:2px solid var(--text-primary);color:var(--text-primary)}",
    ".kg-learn .kg-box{width:24px;height:24px;border-radius:6px;border:1.5px dashed var(--border-stronger);display:flex;align-items:center;justify-content:center;font-size:17px;transition:all .2s}",
    ".kg-learn.on .kg-box{border:2px solid var(--text-primary);background:var(--text-primary);color:var(--surface-2)}",
    ".kg-learn.pop{animation:kgpop .45s cubic-bezier(.3,1.8,.5,1)}",
    "@keyframes kgpop{0%{transform:scale(1)}35%{transform:scale(1.18)}100%{transform:scale(1)}}",
    ".kg-spark{position:absolute;left:26px;top:50%;width:8px;height:8px;border-radius:50%;pointer-events:none;animation:kgburst .7s ease-out forwards}",
    "@keyframes kgburst{from{transform:translate(-50%,-50%) scale(1);opacity:1}to{transform:translate(calc(-50% + var(--dx)),calc(-50% + var(--dy))) scale(.3);opacity:0}}",
    ".kg-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}"
  ].join("");

  var LEGEND_SW = [
    "display:inline-block;width:11px;height:11px;border-radius:2px;background:#D1D1D1;margin-right:5px",
    "display:inline-block;width:11px;height:11px;border-radius:2px;background:#CECBF6;margin-right:5px",
    "display:inline-block;width:11px;height:11px;border-radius:2px;background:#F5C4B3;margin-right:5px",
    "display:inline-block;width:18px;height:11px;border-radius:2px;border:1px dashed var(--border-stronger);margin-right:5px;vertical-align:-1px",
    "display:inline-block;width:18px;height:11px;border-radius:2px;border:2px solid var(--text-primary);margin-right:5px;vertical-align:-1px"
  ];
  var COLORS = ["#1D9E75", "#EF9F27", "#D4537E", "#7F77DD", "#378ADD", "#D85A30"];
  var W = 140, H = 58, X0 = 64, SLOT = 152, ROW = 100, Y0 = 12;

  function h(tag, attrs, parent) {
    var e = document.createElement(tag);
    for (var k in attrs) {
      if (k === "text") e.textContent = attrs[k];
      else e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }
  function s(tag, attrs, parent) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  var katexReady = null;
  function loadKatex() {
    if (window.katex) return Promise.resolve();
    if (katexReady) return katexReady;
    h("link", { rel: "stylesheet", href: KATEX + "katex.min.css" }, document.head);
    katexReady = new Promise(function (res) {
      var sc = h("script", { src: KATEX + "katex.min.js" }, document.head);
      sc.onload = res;
      sc.onerror = res;
    });
    return katexReady;
  }

  function canSend() { return typeof window.sendPrompt === "function"; }

  function openChat(q) {
    if (canSend()) { window.sendPrompt(q); return; }
    var u = "https://claude.ai/new?q=" + encodeURIComponent(q);
    if (typeof window.openLink === "function") window.openLink(u);
    else window.open(u, "_blank");
  }

  function render(G, root) {
    if (typeof root === "string") root = document.querySelector(root);
    if (!root) {
      root = document.getElementById("kg-root");
      if (!root) root = h("div", {}, document.body);
    }
    var L = STR[G.lang] || STR.ko;
    if (!document.getElementById("kg-style")) h("style", { id: "kg-style", text: CSS }, document.head);
    var hasTex = G.nodes.some(function (n) { return n.tex; });
    if (hasTex) loadKatex();

    root.textContent = "";
    h("h2", { "class": "kg-sr", text: G.topic + L.graph }, root);

    var svg = s("svg", { width: "100%", role: "img" }, root);
    var ttl = s("title", {}, svg); ttl.textContent = G.topic + L.graph;
    var defs = s("defs", {}, svg);
    var mk = s("marker", { id: "kg-arrow", viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 6, markerHeight: 6, orient: "auto-start-reverse" }, defs);
    s("path", { d: "M2 1L8 5L2 9", fill: "none", stroke: "context-stroke", "stroke-width": 1.5, "stroke-linecap": "round", "stroke-linejoin": "round" }, mk);
    var gRows = s("g", {}, svg), gEdges = s("g", {}, svg), gSel = s("g", {}, svg), gNodes = s("g", {}, svg), gFx = s("g", {}, svg);

    var leg = h("div", { style: "display:flex;gap:18px;flex-wrap:wrap;align-items:center;font-size:13px;color:var(--text-secondary);margin:8px 0 16px;padding:0 4px" }, root);
    L.legend.forEach(function (t, i) {
      var sp = h("span", {}, leg);
      h("span", { style: LEGEND_SW[i] }, sp);
      sp.appendChild(document.createTextNode(t));
    });

    var card = h("div", { style: "background:var(--surface-2);border:0.5px solid var(--border);border-radius:12px;padding:1.25rem 1.5rem" }, root);
    var head = h("div", { style: "display:flex;justify-content:space-between;align-items:center;gap:12px" }, card);
    var tbox = h("div", { style: "min-width:0" }, head);
    var dTitle = h("p", { style: "font-size:18px;font-weight:500;margin:0" }, tbox);
    var dFull = h("p", { style: "font-size:13px;color:var(--text-secondary);margin:2px 0 0" }, tbox);
    var learnBtn = h("button", { "class": "kg-learn", role: "switch", "aria-checked": "false" }, head);
    var box = h("span", { "class": "kg-box" }, learnBtn);
    h("i", { "class": "ti ti-check", "aria-hidden": "true" }, box);
    h("span", { text: L.learn }, learnBtn);
    var dDesc = h("p", { style: "font-size:15px;line-height:1.7;margin:10px 0 0;color:var(--text-primary)" }, card);
    var dAscii = h("pre", { style: "font-family:var(--font-mono);font-size:13px;line-height:1.45;background:var(--bg-neutral);border-radius:var(--radius);padding:12px 14px;margin:12px 0 0;overflow-x:auto;color:var(--text-primary)" }, card);
    var dTex = h("div", { style: "margin:12px 0 0;padding:4px 14px;border-left:2px solid var(--border-strong);border-radius:0;overflow-x:auto;font-size:15px" }, card);
    var dWhy = h("p", { style: "font-size:14px;color:var(--text-secondary);margin:12px 0 0;line-height:1.6" }, card);
    var btns = h("div", { style: "display:flex;gap:8px;flex-wrap:wrap;margin-top:14px" }, card);
    function chatBtn(label) {
      var b = h("button", {}, btns);
      h("i", { "class": "ti ti-message-plus", "aria-hidden": "true", style: "font-size:16px;vertical-align:-2px;margin-right:4px" }, b);
      b.appendChild(document.createTextNode(label));
      return b;
    }
    var here = canSend();
    var bExplain = chatBtn(here ? L.explainHere : L.explain), bExpand = chatBtn(here ? L.expandHere : L.expand);

    var byId = {}, deps = {}, outs = {}, learned = new Set(), sel = G.target;
    G.nodes.forEach(function (n) { byId[n.id] = n; deps[n.id] = []; outs[n.id] = []; });
    G.edges.forEach(function (e) {
      if (!byId[e[0]] || !byId[e[1]]) { console.warn("kg.js: unknown node in edge", e); return; }
      deps[e[1]].push(e[0]); outs[e[0]].push(e[1]);
    });
    var maxLv = Math.max.apply(null, G.nodes.map(function (n) { return n.lv; }));
    var cols = {};
    G.nodes.forEach(function (n) { (cols[n.lv] = cols[n.lv] || []).push(n); });
    Object.keys(cols).forEach(function (k) {
      var c = cols[k];
      c.forEach(function (n, i) {
        var slot = n.col != null ? n.col : (4 - c.length) / 2 + i;
        n.x = X0 + slot * SLOT; n.y = Y0 + n.lv * ROW;
      });
    });
    svg.setAttribute("viewBox", "0 0 680 " + (Y0 * 2 + maxLv * ROW + H));

    (G.rows || []).forEach(function (r, i) {
      if (i > maxLv) return;
      var t = s("text", { "class": "ts", x: 4, y: Y0 + i * ROW + H / 2, "dominant-baseline": "central" }, gRows);
      t.textContent = r;
    });

    var eEls = G.edges.filter(function (e) { return byId[e[0]] && byId[e[1]]; }).map(function (e) {
      var A = byId[e[0]], B = byId[e[1]];
      var x1 = A.x + W / 2, y1 = A.y + H, x2 = B.x + W / 2, y2 = B.y - 2, m = (y1 + y2) / 2;
      var p = s("path", { "class": "kg-e", d: "M" + x1 + " " + y1 + "C" + x1 + " " + m + "," + x2 + " " + m + "," + x2 + " " + y2, "marker-end": "url(#kg-arrow)" }, gEdges);
      return { a: e[0], b: e[1], p: p };
    });

    var nEls = {};
    G.nodes.forEach(function (n) {
      var g = s("g", { "class": "kg-n" }, gNodes);
      s("rect", { x: n.x, y: n.y, width: W, height: H, rx: 8 }, g);
      var t = s("text", { "class": "th", x: n.x + W / 2, y: n.y + 20, "text-anchor": "middle", "dominant-baseline": "central" }, g);
      t.textContent = n.label;
      var st = s("text", { "class": "ts", x: n.x + W / 2, y: n.y + 40, "text-anchor": "middle", "dominant-baseline": "central" }, g);
      st.textContent = n.sub || "";
      if (n.full) { var tt = s("title", {}, g); tt.textContent = n.full; }
      g.addEventListener("click", function () { sel = n.id; draw(); });
      nEls[n.id] = g;
    });
    var ring = s("rect", { rx: 12, fill: "none", stroke: "#378ADD", "stroke-width": 1.5 }, gSel);

    function closure(id, m) {
      var set = new Set([id]), q = [id];
      while (q.length) {
        var c = q.pop();
        m[c].forEach(function (x) { if (!set.has(x)) { set.add(x); q.push(x); } });
      }
      return set;
    }
    function kind(id) {
      if (id === G.target) return "c-coral";
      return byId[id].lv === 0 ? "c-gray" : "c-purple";
    }
    function renderTex(n) {
      dTex.textContent = "";
      if (!n.tex) { dTex.style.display = "none"; return; }
      dTex.style.display = "block";
      if (window.katex) window.katex.render(n.tex, dTex, { displayMode: true, throwOnError: false, strict: false });
      else {
        dTex.textContent = n.tex;
        loadKatex().then(function () { if (byId[sel] === n && window.katex) renderTex(n); });
      }
    }
    function draw() {
      var up = closure(sel, deps), down = closure(sel, outs);
      var on = new Set(Array.from(up).concat(Array.from(down)));
      G.nodes.forEach(function (n) {
        var g = nEls[n.id];
        g.setAttribute("class", "kg-n " + kind(n.id) + (on.has(n.id) ? "" : " kg-dim"));
        g.querySelector("rect").setAttribute("style", learned.has(n.id)
          ? "stroke:var(--text-primary);stroke-width:2.4;stroke-dasharray:none"
          : "stroke-width:1;stroke-dasharray:5 4;stroke-opacity:.55");
      });
      eEls.forEach(function (e) {
        var hi = (up.has(e.a) && up.has(e.b)) || (down.has(e.a) && down.has(e.b));
        e.p.setAttribute("class", "kg-e" + (hi ? " hi" : "") + (on.has(e.a) && on.has(e.b) ? "" : " kg-dim"));
      });
      var n = byId[sel];
      ring.setAttribute("x", n.x - 6); ring.setAttribute("y", n.y - 6);
      ring.setAttribute("width", W + 12); ring.setAttribute("height", H + 12);
      dTitle.textContent = n.label;
      dFull.textContent = n.full || "";
      dFull.style.display = n.full ? "block" : "none";
      dDesc.textContent = n.desc || "";
      dAscii.textContent = n.ascii || "";
      dAscii.style.display = n.ascii ? "block" : "none";
      renderTex(n);
      dWhy.textContent = (sel === G.target ? L.why : L.rel) + (n.why || "");
      var isOn = learned.has(sel);
      learnBtn.classList.toggle("on", isOn);
      learnBtn.setAttribute("aria-checked", String(isOn));
    }
    function celebrate() {
      learnBtn.classList.remove("pop"); void learnBtn.offsetWidth; learnBtn.classList.add("pop");
      for (var i = 0; i < 18; i++) {
        var sp = h("span", { "class": "kg-spark" }, learnBtn);
        var a = Math.PI * 2 * i / 18 + Math.random() * 0.3, d = 40 + Math.random() * 40;
        sp.style.setProperty("--dx", Math.cos(a) * d + "px");
        sp.style.setProperty("--dy", Math.sin(a) * d + "px");
        sp.style.background = COLORS[i % COLORS.length];
        (function (el) { setTimeout(function () { el.remove(); }, 750); })(sp);
      }
      var n = byId[sel];
      for (var k = 0; k < 2; k++) {
        var r = s("rect", { "class": "kg-ripple", x: n.x, y: n.y, width: W, height: H, rx: 8 }, gFx);
        r.style.animationDelay = k * 0.15 + "s";
        (function (el) { setTimeout(function () { el.remove(); }, 1000); })(r);
      }
    }
    learnBtn.addEventListener("click", function () {
      if (learned.has(sel)) learned.delete(sel);
      else { learned.add(sel); celebrate(); }
      draw();
    });
    bExplain.onclick = function () { openChat(L.pExplain(G.topic, byId[sel])); };
    bExpand.onclick = function () { openChat(L.pExpand(G.topic, byId[sel])); };
    draw();
  }

  window.R = function (strs) { return strs.raw[0].replace(/^\n/, ""); };
  window.KG = { render: render, version: "1" };
})();
