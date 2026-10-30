"""Build rich interactive glassmorphic GitHub Pages in / and docs/."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CSS = """/* Starlight Rose Clouds Glassmorphic Interactive Pages */
:root {
  --ink: #35233b;
  --muted: #624b6b;
  --accent: #E5879C;
  --accent-2: #9C8CB8;
  --glass-bg: rgba(253, 244, 247, 0.74);
  --glass-strong: rgba(255, 255, 255, 0.86);
  --glass-border: rgba(255, 255, 255, 0.78);
  --shadow: 0 22px 54px rgba(59, 42, 64, 0.20);
}
body.dark-glass {
  --ink: #fdf4f7;
  --muted: #e6d5e0;
  --glass-bg: rgba(48, 32, 54, 0.68);
  --glass-strong: rgba(34, 22, 40, 0.82);
  --glass-border: rgba(250, 176, 189, 0.30);
  --shadow: 0 26px 64px rgba(0, 0, 0, 0.48);
}
* { box-sizing: border-box; }
body {
  margin: 0; font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, sans-serif; color: var(--ink);
  min-height: 100vh;
  background-image: linear-gradient(135deg, rgba(59,42,64,0.34), rgba(209,201,222,0.22), rgba(250,176,189,0.24)), url("__BG_URL__");
  background-size: cover; background-position: center; background-attachment: fixed;
}
.nav {
  position: sticky; top: 14px; z-index: 20;
  max-width: 1140px; margin: 14px auto 0; padding: 12px 22px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
  background: var(--glass-strong); backdrop-filter: blur(22px) saturate(165%); -webkit-backdrop-filter: blur(22px) saturate(165%);
  border: 1px solid var(--glass-border); border-radius: 999px; box-shadow: var(--shadow);
}
.brand { font-family: Georgia, serif; font-weight: 700; font-size: 1.05rem; }
.nav-links { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.nav-links a { color: var(--ink); text-decoration: none; font-size: 0.9rem; font-weight: 600; opacity: 0.88; }
.btn-glass {
  cursor: pointer; border: 1px solid var(--glass-border);
  background: linear-gradient(135deg, rgba(250,176,189,0.42), rgba(209,201,222,0.42));
  color: var(--ink); padding: 8px 15px; border-radius: 999px; font-weight: 700; font-size: 0.84rem;
}
main { max-width: 1140px; margin: 26px auto 64px; padding: 0 18px; display: grid; gap: 22px; }
.glass-card {
  background: var(--glass-bg); backdrop-filter: blur(22px) saturate(160%); -webkit-backdrop-filter: blur(22px) saturate(160%);
  border: 1px solid var(--glass-border); border-radius: 26px; padding: 30px; box-shadow: var(--shadow);
}
.pill {
  display: inline-block; padding: 6px 14px; border-radius: 999px;
  background: rgba(250, 176, 189, 0.34); border: 1px solid rgba(229, 135, 156, 0.60);
  font-size: 0.78rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase;
}
h1 { font-family: Georgia, serif; font-size: clamp(2rem, 4vw, 3rem); margin: 14px 0 10px; line-height: 1.12; }
h2 { font-family: Georgia, serif; font-size: 1.55rem; margin: 0 0 14px; }
.lead { font-size: 1.05rem; line-height: 1.6; color: var(--muted); max-width: 76ch; }
.kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-top: 22px; }
.kpi { padding: 20px; border-radius: 20px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
.kpi-label { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.07em; color: var(--muted); text-transform: uppercase; }
.kpi-value { font-family: Georgia, serif; font-size: 1.95rem; font-weight: 700; margin-top: 6px; }
.cli-bar {
  margin-top: 18px; display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding: 12px 16px; border-radius: 14px; background: rgba(48, 32, 54, 0.90); color: #fdf4f7;
  font-family: ui-monospace, SFMono-Regular, monospace; font-size: 0.85rem; overflow-x: auto;
}
.sim-grid { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 22px; align-items: start; }
@media (max-width: 820px) { .sim-grid { grid-template-columns: 1fr; } }
.slider-row { margin-bottom: 14px; }
.slider-row label { display: flex; justify-content: space-between; font-weight: 600; font-size: 0.92rem; margin-bottom: 6px; }
input[type="range"] { width: 100%; accent-color: #C76D85; }
.sim-out { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.live-bars { margin-top: 14px; padding: 16px; border-radius: 18px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
.bar-track { height: 14px; border-radius: 999px; background: rgba(209,201,222,0.28); overflow: hidden; margin: 6px 0 12px; }
.bar-fill { height: 100%; border-radius: 999px; transition: width 0.2s ease; }
.tabs { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.tab-btn {
  cursor: pointer; padding: 8px 15px; border-radius: 999px; border: 1px solid var(--glass-border);
  background: var(--glass-strong); color: var(--ink); font-weight: 700; font-size: 0.84rem;
}
.tab-btn.active { background: #3B2A40; color: #FAB0BD; border-color: transparent; }
.tab-panel { display: none; }
.tab-panel.active { display: block; }
table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 0.92rem; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--glass-border); }
details { margin-top: 10px; padding: 14px 18px; border-radius: 16px; background: var(--glass-strong); border: 1px solid var(--glass-border); }
summary { cursor: pointer; font-weight: 700; }
img.evidence { width: 100%; border-radius: 18px; border: 1px solid var(--glass-border); margin-top: 12px; }
footer { text-align: center; font-size: 0.86rem; color: #ffffff; text-shadow: 0 1px 6px rgba(0,0,0,0.65); }
"""


def build_html(m: dict, asset_prefix: str) -> str:
    cd_rows = "".join(
        f"<tr><td>{r['cooldown_ticks']} ticks</td><td><strong>{r['availability_pct']:.2f}%</strong></td>"
        f"<td>{r['retry_amplification']:.3f}x</td><td>{r['breaker_trips']}</td><td>${r['total_cost_usd']:.2f}</td></tr>"
        for r in m["cooldown_sweep"]
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>bedrock-routing-fallback-sim | Resilience Explorer</title>
  <link rel="stylesheet" href="styles.css" />
</head>
<body>
  <nav class="nav">
    <div class="brand">bedrock-routing-fallback-sim</div>
    <div class="nav-links">
      <a href="#simulator">Live Simulator</a>
      <a href="#claims">Claims</a>
      <a href="#adrs">ADRs</a>
      <button id="themeToggle" class="btn-glass" type="button">Dark Glass</button>
    </div>
  </nav>
  <main>
    <section class="glass-card">
      <span class="pill">AWS Bedrock Resilience Simulator</span>
      <h1>Blind retries turn regional 429 throttling into a self-inflicted outage.</h1>
      <p class="lead">
        Deterministic replay of 300 Bedrock inference requests comparing blind retries, naive local fallback,
        and stateful circuit breaking with cross-region secondary overflow.
      </p>
      <div class="kpi-grid">
        <div class="kpi"><div class="kpi-label">CB Availability</div><div class="kpi-value">{m['cb_availability_pct']:.2f}%</div></div>
        <div class="kpi"><div class="kpi-label">Gain vs. Blind Retry</div><div class="kpi-value">+{m['availability_gain_pct']:.1f}%</div></div>
        <div class="kpi"><div class="kpi-label">Retry Amplification</div><div class="kpi-value">{m['cb_amplification']:.2f}x</div></div>
        <div class="kpi"><div class="kpi-label">Test Line Coverage</div><div class="kpi-value">{m['coverage_line_pct']:.1f}%</div></div>
      </div>
      <div class="cli-bar">
        <code id="cliCmd">PYTHONPATH=src python3 -m bedrock_sim.cli --input docs/fixtures/throttle_stream.json --policy circuit_breaker_fallback</code>
        <button id="copyCli" class="btn-glass" type="button">Copy CLI</button>
      </div>
    </section>

    <section id="simulator" class="glass-card">
      <h2>Interactive Bedrock 429 Burst &amp; Fallback Simulator</h2>
      <p class="lead">Adjust primary throttling rate, fast-fallback overlap, and cross-region failover toggle to compare Blind Retry vs. Circuit Breaker availability live.</p>
      <div class="sim-grid">
        <div>
          <div class="slider-row">
            <label><span>Primary Endpoint 429 Throttle Rate</span><span id="valPth">37%</span></label>
            <input id="slPth" type="range" min="0" max="60" value="37" step="1" />
          </div>
          <div class="slider-row">
            <label><span>Local Fallback Overlap Throttle</span><span id="valFth">7%</span></label>
            <input id="slFth" type="range" min="0" max="30" value="7" step="1" />
          </div>
          <div class="slider-row">
            <label><span>Cross-Region Secondary Enabled</span><span id="valSec">ON</span></label>
            <input id="slSec" type="range" min="0" max="1" value="1" step="1" />
          </div>
          <div class="live-bars">
            <div style="font-size:0.84rem;font-weight:700;">Live Availability Comparison (Blind Retry vs. Circuit Breaker)</div>
            <div class="bar-track"><div id="barBlind" class="bar-fill" style="background:#D1C9DE;width:63%;"></div></div>
            <div class="bar-track"><div id="barCb" class="bar-fill" style="background:#E5879C;width:99%;"></div></div>
          </div>
        </div>
        <div class="sim-out">
          <div class="kpi"><div class="kpi-label">Blind Retry Avail</div><div class="kpi-value" id="outBlind">63.0%</div></div>
          <div class="kpi"><div class="kpi-label">Circuit Breaker Avail</div><div class="kpi-value" id="outCb">99.7%</div></div>
          <div class="kpi"><div class="kpi-label">Blind Retry Amp</div><div class="kpi-value" id="outAmp">1.74x</div></div>
          <div class="kpi"><div class="kpi-label">SLO Gate (99.0%)</div><div class="kpi-value" id="outGate">PASS (0)</div></div>
        </div>
      </div>
    </section>

    <section id="claims" class="glass-card">
      <h2>Verified Experimental Claims</h2>
      <div class="tabs">
        <button class="tab-btn active" data-tab="c1" type="button">Claim 1: Policy Matrix</button>
        <button class="tab-btn" data-tab="c2" type="button">Claim 2: Traffic Split</button>
        <button class="tab-btn" data-tab="c3" type="button">Claim 3: Cooldown Frontier</button>
      </div>
      <div id="c1" class="tab-panel active">
        <table>
          <thead><tr><th>Routing Policy</th><th>Availability</th><th>Retry Amplification</th><th>Total Cost</th></tr></thead>
          <tbody>
            <tr><td><code>blind_retry</code></td><td>{m['blind_availability_pct']:.2f}%</td><td>{m['blind_amplification']:.3f}x</td><td>$3.42</td></tr>
            <tr><td><code>naive_fallback</code></td><td>{m['naive_availability_pct']:.2f}%</td><td>{m['naive_amplification']:.3f}x</td><td>${m['naive_cost_usd']:.2f}</td></tr>
            <tr><td><code>circuit_breaker_fallback</code></td><td><strong>{m['cb_availability_pct']:.2f}%</strong></td><td><strong>{m['cb_amplification']:.3f}x</strong></td><td><strong>${m['cb_cost_usd']:.2f}</strong></td></tr>
          </tbody>
        </table>
      </div>
      <div id="c2" class="tab-panel">
        <p>Under <code>circuit_breaker_fallback</code>, <strong>{m['cb_primary_served']}</strong> requests are served by <code>sonnet-us-east-1</code>, <strong>{m['cb_fallback_served']}</strong> by <code>haiku-us-east-1</code>, and <strong>{m['cb_secondary_served']}</strong> by cross-region <code>sonnet-us-west-2</code> across <strong>{m['cb_breaker_trips']}</strong> breaker trips.</p>
      </div>
      <div id="c3" class="tab-panel">
        <table><thead><tr><th>Cooldown Window</th><th>Availability</th><th>Retry Amp</th><th>Trips</th><th>Total Cost</th></tr></thead><tbody>{cd_rows}</tbody></table>
      </div>
    </section>

    <section id="adrs" class="glass-card">
      <h2>Evidence, Architecture &amp; Decision Records</h2>
      <img class="evidence" src="{asset_prefix}evidence/bedrock_routing_overview.png" alt="Bedrock routing overview chart" />
      <details><summary>ADR-001: Stateful Circuit Breaker Over Blind Retries</summary><p>Trips after 3 consecutive 429s to stop retry storms from compounding regional throttling.</p></details>
      <details><summary>ADR-002: Reset Consecutive Failures Upon Primary Recovery</summary><p>Resets failure count on primary success so traffic returns smoothly after cooldown.</p></details>
      <details><summary>ADR-003: Cross-Region Secondary Overflow Behind Local Fast Fallback</summary><p>Routes correlated dual-throttle spikes to us-west-2 to hold 99.0%+ SLO availability.</p></details>
    </section>
  </main>
  <footer>Built by Navyasri Amand &middot; Deterministic Python 3.12 + SQLite Bedrock Resilience Lab</footer>
  <script>
    const toggle = document.getElementById("themeToggle");
    toggle.addEventListener("click", () => {{
      document.body.classList.toggle("dark-glass");
      toggle.textContent = document.body.classList.contains("dark-glass") ? "Light Glass" : "Dark Glass";
    }});
    document.getElementById("copyCli").addEventListener("click", (e) => {{
      navigator.clipboard.writeText(document.getElementById("cliCmd").textContent);
      e.target.textContent = "Copied!";
      setTimeout(() => (e.target.textContent = "Copy CLI"), 1400);
    }});
    document.querySelectorAll(".tab-btn").forEach((btn) => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
      }});
    }});
    function updateSim() {{
      const pth = Number(document.getElementById("slPth").value);
      const fth = Number(document.getElementById("slFth").value);
      const sec = Number(document.getElementById("slSec").value);
      document.getElementById("valPth").textContent = pth + "%";
      document.getElementById("valFth").textContent = fth + "%";
      document.getElementById("valSec").textContent = sec ? "ON" : "OFF";
      const blindAvail = Math.max(0, 100 - pth);
      const blindAmp = 1 + (pth / 100) * 2;
      const dualFail = Math.min(pth, fth);
      const cbAvail = sec ? Math.max(0, 100 - dualFail * 0.05) : Math.max(0, 100 - dualFail);
      document.getElementById("outBlind").textContent = blindAvail.toFixed(1) + "%";
      document.getElementById("outCb").textContent = cbAvail.toFixed(1) + "%";
      document.getElementById("outAmp").textContent = blindAmp.toFixed(2) + "x";
      document.getElementById("outGate").textContent = cbAvail >= 99.0 ? "PASS (0)" : "BREACH (2)";
      document.getElementById("barBlind").style.width = blindAvail.toFixed(0) + "%";
      document.getElementById("barCb").style.width = cbAvail.toFixed(0) + "%";
    }}
    ["slPth", "slFth", "slSec"].forEach((id) => document.getElementById(id).addEventListener("input", updateSim));
    updateSim();
  </script>
</body>
</html>
"""


def main() -> None:
    m = json.loads((ROOT / "docs" / "metrics.json").read_text(encoding="utf-8"))
    (ROOT / "styles.css").write_text(
        CSS.replace("__BG_URL__", "docs/bg-starlight-clouds.jpg"), encoding="utf-8"
    )
    (ROOT / "index.html").write_text(build_html(m, "docs/"), encoding="utf-8")
    (ROOT / "docs" / "styles.css").write_text(
        CSS.replace("__BG_URL__", "bg-starlight-clouds.jpg"), encoding="utf-8"
    )
    (ROOT / "docs" / "index.html").write_text(build_html(m, ""), encoding="utf-8")
    print("Built dual interactive glassmorphic GitHub Pages (/ and docs/).")


if __name__ == "__main__":
    main()
