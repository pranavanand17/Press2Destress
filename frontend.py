import io
import os
import random
from datetime import datetime

import pandas as pd
import requests
import streamlit as st
import streamlit.components.v1 as components

DEFAULT_API = "http://127.0.0.1:5000"

PAGE_HOME = "home"
PAGE_ASSESSMENT = "assessment"
PAGE_BREATHE = "breathe"
PAGE_GROUNDING = "grounding"
PAGE_JOURNAL = "journal"
PAGE_HISTORY = "history"
PAGE_TIPS = "tips"
PAGE_ABOUT = "about"

st.set_page_config(
    page_title="Press2Destress",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "history_rows" not in st.session_state:
    st.session_state.history_rows = []
if "journal_entries" not in st.session_state:
    st.session_state.journal_entries = []
if "page" not in st.session_state:
    st.session_state.page = PAGE_HOME


def api_base() -> str:
    return os.environ.get("PRESS2DESTRESS_API_URL", DEFAULT_API).rstrip("/")


def _inject_css():
    st.markdown(
        """
        <style>
          html {
            scroll-behavior: smooth;
            scroll-padding-top: calc(3.5rem + env(safe-area-inset-top, 0px));
          }
          [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }

          .stApp {
            overflow-x: hidden;
            overflow-y: auto;
            min-height: 100vh;
          }

          [data-testid="stAppViewContainer"] {
            overflow-x: hidden;
            overflow-y: visible;
          }

          section[data-testid="stMain"], section.main {
            overflow-x: hidden;
          }

          /* Wide layout: keep side padding from blowing past the viewport */
          section[data-testid="stMain"] > div,
          section.main > div {
            max-width: 100%;
            box-sizing: border-box;
            padding-left: clamp(0.25rem, 1.5vw, 1rem) !important;
            padding-right: clamp(0.25rem, 1.5vw, 1rem) !important;
          }

          /* Main column: fits viewport, room to scroll vertically */
          div[data-testid="stAppViewContainer"] section.main > div,
          div[data-testid="stAppViewContainer"] .main > div.block-container {
            max-width: 100%;
          }

          div[data-testid="stAppViewContainer"] .main .block-container {
            padding-top: max(1.25rem, env(safe-area-inset-top, 0px)) !important;
            padding-left: clamp(0.75rem, 3vw, 1.5rem) !important;
            padding-right: clamp(0.75rem, 3vw, 1.5rem) !important;
            padding-bottom: 3rem !important;
            max-width: min(1180px, calc(100vw - 1.5rem)) !important;
            margin-left: auto !important;
            margin-right: auto !important;
            box-sizing: border-box !important;
          }

          [data-testid="column"] {
            min-width: 0 !important;
          }

          /* Breathing room before first control on any page */
          .p2d-top-spacer {
            display: block;
            height: clamp(6px, 1.2vh, 14px);
            min-height: 6px;
          }

          div.stMetric {
            background: linear-gradient(135deg, rgba(0,120,90,0.08), rgba(80,0,120,0.06));
            padding: 1rem;
            border-radius: 12px;
          }

          .hub-shell {
            width: 100%;
            max-width: 100%;
            box-sizing: border-box;
            margin: 0;
            padding: 0;
          }

          .hub-hero {
            text-align: center;
            box-sizing: border-box;
            width: 100%;
            max-width: 100%;
            margin-left: auto;
            margin-right: auto;
            padding: clamp(1.1rem, 3vw, 1.85rem) clamp(0.85rem, 3vw, 1.25rem);
            border-radius: 18px;
            background: linear-gradient(145deg, rgba(45, 143, 110, 0.2), rgba(26, 60, 80, 0.38));
            background-size: 180% 180%;
            animation: p2d-hero-drift 20s ease-in-out infinite;
            border: 1px solid rgba(255,255,255,0.1);
            margin-bottom: 1.35rem;
          }

          @keyframes p2d-hero-drift {
            0%, 100% { background-position: 0% 40%; }
            50% { background-position: 100% 60%; }
          }

          .hub-hero h1 {
            font-size: clamp(1.55rem, 4.5vw, 2.35rem);
            font-weight: 700;
            margin: 0 0 0.45rem 0;
            letter-spacing: -0.02em;
            line-height: 1.15;
          }

          .hub-hero p {
            color: rgba(255,255,255,0.78);
            font-size: clamp(0.92rem, 2.4vw, 1.05rem);
            max-width: 34rem;
            margin: 0 auto;
            line-height: 1.45;
          }

          .hub-card {
            border-radius: 16px;
            padding: 1rem 1.1rem 0.95rem;
            min-height: 118px;
            box-sizing: border-box;
            width: 100%;
            max-width: 100%;
            background: linear-gradient(160deg, rgba(255,255,255,0.08), rgba(255,255,255,0.03));
            border: 1px solid rgba(255,255,255,0.1);
            transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s;
            margin-bottom: 0.4rem;
          }

          .hub-card:hover {
            border-color: rgba(122, 240, 197, 0.35);
            box-shadow: 0 8px 28px rgba(0,0,0,0.22);
            transform: translateY(-1px);
          }

          .hub-card .emoji { font-size: 1.6rem; margin-bottom: 0.3rem; }
          .hub-card h3 {
            font-size: 1.02rem;
            font-weight: 600;
            margin: 0 0 0.3rem 0;
            line-height: 1.25;
          }
          .hub-card .desc {
            font-size: 0.84rem;
            color: rgba(255,255,255,0.68);
            line-height: 1.4;
            margin: 0;
          }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _nav_back():
    if st.button("← Home", key="nav_back_hub"):
        st.session_state.page = PAGE_HOME
        st.rerun()


def render_home():
    st.markdown(
        '<div class="p2d-top-spacer" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
        <div class="hub-shell">
        <div class="hub-hero">
          <h1>Press2Destress</h1>
          <p>Stress check-ins, guided breathing, grounding exercises, and a simple journal — choose a tool below.</p>
        </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cards = [
        (PAGE_ASSESSMENT, "📊", "Stress check", "Questions about sleep, study, and daily habits—a score and practical suggestions."),
        (PAGE_BREATHE, "🫁", "Breathing session", "Timed inhale, hold, and exhale with a steady visual guide."),
        (PAGE_GROUNDING, "🌳", "5-4-3-2-1 grounding", "A short sensory exercise, one sense at a time."),
        (PAGE_JOURNAL, "📝", "Mood journal", "Brief entries you can keep or export."),
        (PAGE_HISTORY, "📈", "History", "Review past check-ins and how your score changed over time."),
        (PAGE_TIPS, "💡", "Wellness tips", "Ideas for sleep, focus, and recovery—see one at random if you like."),
        (PAGE_ABOUT, "🧠", "How it works", "How your score is estimated and what to use it for."),
    ]

    for row_start in range(0, len(cards), 3):
        row = cards[row_start : row_start + 3]
        cols = st.columns(len(row))
        for col, (page_id, emoji, title, desc) in zip(cols, row):
            with col:
                st.markdown(
                    f"""
                    <div class="hub-card">
                      <div class="emoji">{emoji}</div>
                      <h3>{title}</h3>
                      <p class="desc">{desc}</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(f"Open · {title}", key=f"open_{page_id}", use_container_width=True):
                    st.session_state.page = page_id
                    st.rerun()


def breathing_session_html() -> str:
    return """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    height: 100%;
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    background: linear-gradient(165deg, #0c1218 0%, #152228 45%, #0a141c 100%);
    color: #e8f2ec;
  }
  .wrap {
    min-height: 440px;
    padding: 20px 16px 28px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .sub {
    font-size: 0.82rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    opacity: 0.55;
    margin-bottom: 10px;
  }
  .bubble-ring {
    position: relative;
    width: 200px;
    height: 200px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 8px 0 20px;
  }
  .bubble {
    width: 108px;
    height: 108px;
    border-radius: 50%;
    background: radial-gradient(circle at 30% 28%, #b8f5dc, #38b88a 42%, #1e6b52 100%);
    box-shadow:
      0 0 0 0 rgba(60, 210, 160, 0.25),
      inset 0 -12px 28px rgba(0,0,0,0.22);
    animation: breathe-pulse var(--dur, 3s) ease-in-out infinite;
  }
  @keyframes breathe-pulse {
    0%, 100% { transform: scale(0.96); opacity: 0.9; }
    50% {
      transform: scale(1.2);
      opacity: 1;
      box-shadow:
        0 0 52px rgba(90, 235, 190, 0.42),
        inset 0 -10px 24px rgba(0,0,0,0.12);
    }
  }
  .phase-big {
    font-size: 1.85rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 6px;
    min-height: 2.2rem;
    text-align: center;
  }
  .line-label {
    font-size: 0.95rem;
    opacity: 0.75;
    margin-bottom: 10px;
    text-align: center;
  }
  .nums {
    font-size: 1.5rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    text-align: center;
    min-height: 2.2rem;
    letter-spacing: 0.2em;
  }
  .nums span {
    display: inline-block;
    margin: 0 0.06em;
    opacity: 0.28;
    transition: opacity 0.15s, transform 0.15s, color 0.15s;
  }
  .nums span.hit {
    opacity: 1;
    color: #7af0c5;
    transform: scale(1.18);
    text-shadow: 0 0 28px rgba(122,240,197,0.45);
  }
  .nums span.past {
    opacity: 0.55;
    color: rgba(232,242,236,0.85);
  }
  .btns {
    margin-top: 22px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  .btn-go {
    border: none;
    border-radius: 999px;
    padding: 13px 32px;
    font-size: 1rem;
    font-weight: 700;
    cursor: pointer;
    color: #052018;
    background: linear-gradient(135deg, #5ee9c1, #22a97a);
    box-shadow: 0 4px 24px rgba(34, 169, 122, 0.35);
  }
  .btn-go:disabled {
    opacity: 0.45;
    cursor: not-allowed;
    box-shadow: none;
  }
  .btn-stop {
    border: 1px solid rgba(138, 180, 168, 0.45);
    border-radius: 999px;
    padding: 9px 22px;
    font-size: 0.9rem;
    cursor: pointer;
    color: #a8cfc0;
    background: transparent;
  }
  .good {
    margin-top: 20px;
    font-size: 1.65rem;
    font-weight: 700;
    color: #7af0c5;
    text-align: center;
  }
  .good small {
    display: block;
    margin-top: 8px;
    font-size: 0.95rem;
    font-weight: 500;
    opacity: 0.75;
    color: #c5e5d8;
  }
</style>
</head>
<body>
<div class="wrap">
  <div class="sub">Breathing</div>
  <div class="bubble-ring"><div class="bubble" id="bubble"></div></div>
  <div class="phase-big" id="phaseEl"></div>
  <div class="line-label" id="lineLabel"></div>
  <div class="nums" id="numsEl"></div>
  <div class="btns">
    <button class="btn-go" id="startBtn" type="button">Start session</button>
    <button class="btn-stop" id="stopBtn" type="button" style="display:none">Stop</button>
  </div>
  <div class="good" id="goodEl" style="display:none">Good :)<small>Take a normal breath whenever you’re ready.</small></div>
</div>
<script>
(function () {
  var seq = [5, 4, 3, 2, 1];
  var phases = [
    { name: 'Inhale', dur: '2.6s' },
    { name: 'Hold', dur: '3.2s' },
    { name: 'Exhale', dur: '3.8s' }
  ];
  var stopped = false;
  var running = false;

  function setPulse(secondsStr) {
    document.documentElement.style.setProperty('--dur', secondsStr);
  }

  function renderNums(phaseName, activeVal) {
    var el = document.getElementById('numsEl');
    var parts = seq.map(function (n) {
      var cls = n === activeVal ? 'hit' : n > activeVal ? 'past' : '';
      return '<span class="' + cls + '">' + n + '</span>';
    });
    document.getElementById('phaseEl').textContent = phaseName;
    document.getElementById('lineLabel').textContent = phaseName + '  ·  ' + seq.join(' ');
    el.innerHTML = parts.join('');
  }

  function wait(ms) {
    return new Promise(function (res) { setTimeout(res, ms); });
  }

  function clearBoard() {
    document.getElementById('phaseEl').textContent = '';
    document.getElementById('lineLabel').textContent = '';
    document.getElementById('numsEl').innerHTML = '';
    document.getElementById('goodEl').style.display = 'none';
  }

  document.getElementById('startBtn').addEventListener('click', async function () {
    if (running) return;
    running = true;
    stopped = false;
    document.getElementById('startBtn').disabled = true;
    document.getElementById('stopBtn').style.display = 'block';
    document.getElementById('goodEl').style.display = 'none';
    clearBoard();

    for (var p = 0; p < phases.length && !stopped; p++) {
      var ph = phases[p];
      setPulse(ph.dur);
      for (var i = 0; i < seq.length && !stopped; i++) {
        renderNums(ph.name, seq[i]);
        await wait(1000);
      }
    }

    if (!stopped) {
      document.getElementById('phaseEl').textContent = '';
      document.getElementById('lineLabel').textContent = '';
      document.getElementById('numsEl').innerHTML = '';
      document.getElementById('goodEl').style.display = 'block';
      setPulse('3s');
    }

    running = false;
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').style.display = 'none';
  });

  document.getElementById('stopBtn').addEventListener('click', function () {
    stopped = true;
    clearBoard();
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').style.display = 'none';
  });

  setPulse('3s');
})();
</script>
</body>
</html>
"""


def grounding_session_html() -> str:
    return r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    height: 100%;
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    background: linear-gradient(165deg, #0e1118 0%, #161b26 48%, #0c1016 100%);
    color: #e8ecf0;
  }
  .wrap {
    min-height: 460px;
    padding: 18px 14px 26px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }
  .sub {
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    opacity: 0.5;
    margin-bottom: 8px;
  }
  .glyph-wrap {
    width: 168px;
    height: 168px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 6px 0 14px;
    position: relative;
  }
  .glyph-ring {
    position: absolute;
    inset: 0;
    border-radius: 50%;
    opacity: 0.45;
    animation: ring-pulse var(--dur, 3.2s) ease-in-out infinite;
  }
  @keyframes ring-pulse {
    0%, 100% { transform: scale(0.92); opacity: 0.35; }
    50% { transform: scale(1.05); opacity: 0.55; }
  }
  .glyph {
    font-size: 4.25rem;
    line-height: 1;
    position: relative;
    z-index: 1;
    animation: glyph-float var(--dur, 3.2s) ease-in-out infinite;
    filter: drop-shadow(0 8px 24px rgba(0,0,0,0.35));
  }
  @keyframes glyph-float {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-6px); }
  }
  .theme-see .glyph-ring {
    background: radial-gradient(circle, rgba(120, 190, 255, 0.35) 0%, transparent 70%);
    box-shadow: 0 0 60px rgba(100, 170, 255, 0.2);
  }
  .theme-touch .glyph-ring {
    background: radial-gradient(circle, rgba(255, 180, 120, 0.32) 0%, transparent 70%);
    box-shadow: 0 0 60px rgba(255, 160, 100, 0.18);
  }
  .theme-hear .glyph-ring {
    background: radial-gradient(circle, rgba(180, 140, 255, 0.3) 0%, transparent 70%);
    box-shadow: 0 0 60px rgba(160, 120, 255, 0.2);
  }
  .theme-smell .glyph-ring {
    background: radial-gradient(circle, rgba(200, 220, 140, 0.28) 0%, transparent 70%);
    box-shadow: 0 0 55px rgba(190, 210, 120, 0.16);
  }
  .theme-taste .glyph-ring {
    background: radial-gradient(circle, rgba(255, 140, 160, 0.28) 0%, transparent 70%);
    box-shadow: 0 0 55px rgba(255, 130, 150, 0.15);
  }
  .sense-title {
    font-size: 1.05rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    opacity: 0.72;
    margin-bottom: 4px;
    text-align: center;
  }
  .count-prompt {
    font-size: 1.65rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0 0 10px;
    text-align: center;
    min-height: 2.3rem;
  }
  .hint {
    font-size: 0.95rem;
    line-height: 1.55;
    opacity: 0.78;
    max-width: 22rem;
    text-align: center;
    margin: 0 14px 14px;
    font-weight: 450;
  }
  .nums {
    font-size: 1.35rem;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    text-align: center;
    min-height: 2rem;
    letter-spacing: 0.18em;
  }
  .nums span {
    display: inline-block;
    margin: 0 0.06em;
    opacity: 0.26;
    transition: opacity 0.15s, transform 0.15s, color 0.15s;
  }
  .nums span.hit {
    opacity: 1;
    transform: scale(1.14);
    text-shadow: 0 0 22px rgba(255,255,255,0.25);
  }
  .nums span.past {
    opacity: 0.52;
  }
  .btns {
    margin-top: 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }
  .btn-go {
    border: none;
    border-radius: 999px;
    padding: 12px 30px;
    font-size: 0.98rem;
    font-weight: 700;
    cursor: pointer;
    color: #0a0e14;
    background: linear-gradient(135deg, #a8d4ff, #6aa7ff);
    box-shadow: 0 4px 22px rgba(100, 160, 255, 0.3);
  }
  .btn-go:disabled {
    opacity: 0.45;
    cursor: not-allowed;
    box-shadow: none;
  }
  .btn-stop {
    border: 1px solid rgba(160, 175, 195, 0.4);
    border-radius: 999px;
    padding: 8px 20px;
    font-size: 0.88rem;
    cursor: pointer;
    color: #b0b8c8;
    background: transparent;
  }
  .done {
    margin-top: 18px;
    font-size: 1.35rem;
    font-weight: 700;
    text-align: center;
    color: #b8d9ff;
  }
  .done small {
    display: block;
    margin-top: 8px;
    font-size: 0.92rem;
    font-weight: 500;
    opacity: 0.72;
    color: #aeb8c8;
  }
  #stageRoot { width: 100%; display: flex; flex-direction: column; align-items: center; }
</style>
</head>
<body>
<div class="wrap">
  <div class="sub">5 · 4 · 3 · 2 · 1</div>
  <div id="stageRoot">
    <div class="glyph-wrap theme-see" id="glyphWrap">
      <div class="glyph-ring" id="glyphRing"></div>
      <div class="glyph" id="glyphEmoji" aria-hidden="true">👁</div>
    </div>
    <div class="sense-title" id="senseTitle">Sight</div>
    <div class="count-prompt" id="countPrompt">Five things you see</div>
    <p class="hint" id="hintText"></p>
    <div class="nums" id="numsEl"></div>
  </div>
  <div class="btns">
    <button class="btn-go" id="startBtn" type="button">Start</button>
    <button class="btn-stop" id="stopBtn" type="button" style="display:none">Stop</button>
  </div>
  <div class="done" id="doneEl" style="display:none">You're here.<small>Whenever you're ready, look up and go on with your day.</small></div>
</div>
<script>
(function () {
  var seq = [5, 4, 3, 2, 1];
  var rounds = [
    {
      theme: 'see',
      emoji: '👁',
      title: 'Sight',
      prompt: 'Five things you see',
      dur: '2.8s',
      hint: 'Let your eyes rest on small things you usually rush past—a patch of light, a texture, the corner of a window.'
    },
    {
      theme: 'touch',
      emoji: '✋',
      title: 'Touch',
      prompt: 'Four things you can touch',
      dur: '3s',
      hint: 'Pressure, fabric, warmth, cool air on skin. Your chair, your sleeves, the floor—anything real counts.'
    },
    {
      theme: 'hear',
      emoji: '👂',
      title: 'Sound',
      prompt: 'Three things you hear',
      dur: '3.2s',
      hint: 'Listen under the obvious sound. A fan, a far-off voice, the room\'s own quiet hum.'
    },
    {
      theme: 'smell',
      emoji: '👃',
      title: 'Smell',
      prompt: 'Two things you smell',
      dur: '3s',
      hint: 'If nothing stands out, take one slow breath. Soap, coffee, paper, skin—neutral is still something.'
    },
    {
      theme: 'taste',
      emoji: '👅',
      title: 'Taste',
      prompt: 'One thing you taste',
      dur: '2.8s',
      hint: 'Whatever is in your mouth right now, or the plain taste of nothing much—no performance, just notice.'
    }
  ];
  var stopped = false;
  var running = false;
  var wrap = document.getElementById('glyphWrap');

  function setTheme(theme, dur) {
    wrap.className = 'glyph-wrap theme-' + theme;
    document.documentElement.style.setProperty('--dur', dur);
  }

  function renderNums(activeVal) {
    var el = document.getElementById('numsEl');
    var parts = seq.map(function (n) {
      var cls = n === activeVal ? 'hit' : n > activeVal ? 'past' : '';
      return '<span class="' + cls + '">' + n + '</span>';
    });
    el.innerHTML = parts.join('');
  }

  function applyRound(r) {
    document.getElementById('glyphEmoji').textContent = r.emoji;
    document.getElementById('senseTitle').textContent = r.title;
    document.getElementById('countPrompt').textContent = r.prompt;
    document.getElementById('hintText').textContent = r.hint;
    setTheme(r.theme, r.dur);
  }

  function wait(ms) {
    return new Promise(function (res) { setTimeout(res, ms); });
  }

  function clearSession() {
    document.getElementById('numsEl').innerHTML = '';
    document.getElementById('doneEl').style.display = 'none';
  }

  document.getElementById('startBtn').addEventListener('click', async function () {
    if (running) return;
    running = true;
    stopped = false;
    document.getElementById('startBtn').disabled = true;
    document.getElementById('stopBtn').style.display = 'block';
    document.getElementById('doneEl').style.display = 'none';

    for (var r = 0; r < rounds.length && !stopped; r++) {
      applyRound(rounds[r]);
      for (var i = 0; i < seq.length && !stopped; i++) {
        renderNums(seq[i]);
        await wait(1000);
      }
    }

    if (!stopped) {
      document.getElementById('numsEl').innerHTML = '';
      document.getElementById('doneEl').style.display = 'block';
    }

    running = false;
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').style.display = 'none';
  });

  document.getElementById('stopBtn').addEventListener('click', function () {
    stopped = true;
    clearSession();
    document.getElementById('startBtn').disabled = false;
    document.getElementById('stopBtn').style.display = 'none';
  });

  applyRound(rounds[0]);
})();
</script>
</body>
</html>
"""


def fetch_predict(payload: dict) -> dict:
    r = requests.post(f"{api_base()}/predict", json=payload, timeout=10)
    r.raise_for_status()
    return r.json()


def tab_assessment():
    st.subheader("Stress check")
    st.caption(
        "Adjust the sliders to match a typical day. You will get a stress score from 0–10 and suggestions you can act on."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        sleep = st.slider("Sleep hours (last night)", 0.0, 10.0, 5.0, 0.5, key="sl_sleep")
        study = st.slider("Study hours (today)", 0.0, 12.0, 6.0, 0.5, key="sl_study")
    with col2:
        screen = st.slider("Screen time (hours)", 0.0, 10.0, 5.0, 0.5, key="sl_screen")
        workload = st.slider("Workload pressure (1–10)", 0.0, 10.0, 5.0, 0.5, key="sl_work")
    with col3:
        exercise = st.slider(
            "Exercise / movement (0–10)",
            0.0,
            10.0,
            5.0,
            0.5,
            help="Overall movement and activity lately, on a 0–10 scale.",
            key="sl_ex",
        )
        caffeine = st.slider(
            "Caffeine load (0–10)",
            0.0,
            10.0,
            3.0,
            0.5,
            help="How much caffeine you have had or usually rely on, on a 0–10 scale.",
            key="sl_caf",
        )

    run = st.button("See results", type="primary", use_container_width=True)

    if run:
        payload = {
            "sleep": sleep,
            "study": study,
            "screen": screen,
            "workload": workload,
            "exercise": exercise,
            "caffeine": caffeine,
        }
        try:
            data = fetch_predict(payload)
        except requests.RequestException:
            st.error("We could not reach the service. Please check your connection and try again.")
            return

        score = data["stress_score"]
        level = data["stress_level"]
        st.session_state.history_rows.append(
            {
                "time": datetime.now().isoformat(timespec="seconds"),
                "stress_score": score,
                "level": level,
                "sleep": sleep,
                "study": study,
                "screen": screen,
                "workload": workload,
                "exercise": exercise,
                "caffeine": caffeine,
            }
        )

        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            st.metric("Stress score (0–10)", f"{score:.2f}")
        with c2:
            st.metric("Level", level)
        with c3:
            st.progress(min(1.0, max(0.0, score / 10.0)))

        if level == "Low":
            st.success("Your answers suggest lower stress right now. Keep the routines that are working.")
        elif level == "Medium":
            st.warning("Your answers suggest moderate stress. Small changes to sleep or workload often help.")
        else:
            st.error("Your answers suggest high stress. Prioritize rest, boundaries, and support if you need it.")

        st.markdown("**Suggestions**")
        for t in data.get("tips", []):
            st.markdown(f"- {t}")


def tab_breathe():
    st.subheader("Breathing session")
    st.caption(
        "Tap **Start session** below. One guided round: inhale, hold, then exhale—about five seconds per step, with a steady visual."
    )
    components.html(breathing_session_html(), height=520, scrolling=False)


def tab_grounding():
    st.subheader("5-4-3-2-1 grounding")
    st.caption(
        "Tap **Start**. Each step uses a different sense, its own cue, and a countdown—nothing is saved when you leave."
    )
    components.html(grounding_session_html(), height=560, scrolling=False)


def tab_journal():
    st.subheader("Quick mood journal")
    mood = st.select_slider(
        "Mood",
        options=["Rough", "Low", "OK", "Good", "Great"],
        value="OK",
    )
    note = st.text_area("Notes (optional)", height=120, placeholder="One line about what mattered today…")
    if st.button("Save entry", use_container_width=True):
        st.session_state.journal_entries.append(
            {"time": datetime.now().isoformat(timespec="seconds"), "mood": mood, "note": note.strip()}
        )
        st.success("Saved.")

    if st.session_state.journal_entries:
        st.dataframe(
            pd.DataFrame(st.session_state.journal_entries),
            use_container_width=True,
            hide_index=True,
        )
        buf = io.StringIO()
        pd.DataFrame(st.session_state.journal_entries).to_csv(buf, index=False)
        st.download_button(
            "Download journal CSV",
            buf.getvalue(),
            file_name="press2destress_journal.csv",
            mime="text/csv",
        )


def tab_history():
    st.subheader("History")
    if not st.session_state.history_rows:
        st.info("Complete a stress check from the home page to see your history here.")
        return
    df = pd.DataFrame(st.session_state.history_rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.line_chart(df.set_index("time")["stress_score"])

    buf = io.StringIO()
    df.to_csv(buf, index=False)
    st.download_button(
        "Download history CSV",
        buf.getvalue(),
        file_name="press2destress_history.csv",
        mime="text/csv",
    )


def tab_tips():
    st.subheader("Wellness tips")
    try:
        r = requests.get(f"{api_base()}/tips", timeout=5)
        r.raise_for_status()
        tips = r.json().get("tips", [])
    except requests.RequestException:
        tips = []

    if not tips:
        st.warning("Tips are temporarily unavailable. Here are a few to browse:")
        tips = [
            {"title": "Hydration", "body": "Water first; stress and focus both track hydration."},
            {"title": "Single task", "body": "One browser tab for deep work when possible."},
        ]

    for t in tips:
        with st.expander(t["title"]):
            st.write(t["body"])

    if st.button("Shuffle a random tip"):
        pick = random.choice(tips)
        st.info(f"**{pick['title']}** — {pick['body']}")


def tab_about():
    st.subheader("How it works")
    st.markdown(
        """
        **Press2Destress** estimates stress from the sliders using **fuzzy logic**. Your answers are described
        in plain-language bands (for example, lower sleep or higher workload), and those descriptions are
        combined with rules to produce a **score from 0–10** and a **low, medium, or high** band. That way,
        the model can reflect combinations—such as little sleep together with heavy study—that a single
        fixed formula might smooth over.

        **Important**  
        This tool is for self-reflection and wellness planning, not a medical or psychological diagnosis.
        If stress or mood is ongoing or overwhelming, consider speaking with a qualified professional or
        resources available through your school or community.
        """
    )
    st.divider()
    st.markdown("**What goes into the score**")
    st.markdown(
        "Sleep, study time, screen time, how heavy your workload feels, movement or exercise, and caffeine—"
        "each contributes to the result you see after you tap **See results**."
    )


def render_subpage():
    st.markdown(
        '<div class="p2d-top-spacer" aria-hidden="true"></div>',
        unsafe_allow_html=True,
    )
    _nav_back()
    page = st.session_state.page
    if page == PAGE_ASSESSMENT:
        tab_assessment()
    elif page == PAGE_BREATHE:
        tab_breathe()
    elif page == PAGE_GROUNDING:
        tab_grounding()
    elif page == PAGE_JOURNAL:
        tab_journal()
    elif page == PAGE_HISTORY:
        tab_history()
    elif page == PAGE_TIPS:
        tab_tips()
    elif page == PAGE_ABOUT:
        tab_about()


def main():
    _inject_css()

    if st.session_state.page == PAGE_HOME:
        render_home()
    else:
        render_subpage()


if __name__ == "__main__":
    main()
