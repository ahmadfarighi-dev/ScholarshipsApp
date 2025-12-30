#!/usr/bin/env python3
"""
Personal Scholarship Aggregator (local-only)

Runs a small local website with a "Load" button that aggregates scholarship
listings from configurable sources (RSS/Atom feeds by default) and provides
an autofill bookmarklet to help fill common application fields.
"""

from __future__ import annotations

import datetime as _dt
import re
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

import feedparser
import requests
from flask import Flask, jsonify, render_template_string, request


app = Flask(__name__)


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    kind: str  # "rss"
    url: str


# NOTE:
# - Many big scholarship sites block scraping and/or have strict Terms.
# - RSS/Atom feeds are the most reliable for a personal aggregator.
# - You can add/remove sources from this list.
SOURCES: List[Source] = [
    Source(
        id="scholarships360",
        name="Scholarships360 (RSS)",
        kind="rss",
        url="https://scholarships360.org/feed/",
    ),
    Source(
        id="petersons_blog",
        name="Peterson's Blog (RSS)",
        kind="rss",
        url="https://www.petersons.com/blog/feed/",
    ),
    Source(
        id="goingmerry_blog",
        name="Going Merry Blog (RSS)",
        kind="rss",
        url="https://www.goingmerry.com/blog/feed/",
    ),
    Source(
        id="college_scholarships",
        name="CollegeScholarships.org (RSS)",
        kind="rss",
        url="https://www.collegescholarships.org/blog/feed/",
    ),
]


HTTP_TIMEOUT_SECONDS = 20
USER_AGENT = "PersonalScholarshipAggregator/1.0 (local-only)"

# Very small in-memory cache so repeated clicks don't hammer sources.
_CACHE: Dict[str, Tuple[float, Any]] = {}
_CACHE_TTL_SECONDS = 10 * 60


def _now_iso() -> str:
    return _dt.datetime.now(tz=_dt.timezone.utc).isoformat()


def _cache_get(key: str) -> Optional[Any]:
    hit = _CACHE.get(key)
    if not hit:
        return None
    ts, val = hit
    if time.time() - ts > _CACHE_TTL_SECONDS:
        _CACHE.pop(key, None)
        return None
    return val


def _cache_set(key: str, val: Any) -> None:
    _CACHE[key] = (time.time(), val)


def _clean_text(s: str) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip())
    return s


def _parse_entry_date(entry: Any) -> Optional[str]:
    # feedparser entries often have .published_parsed or .updated_parsed
    for attr in ("published_parsed", "updated_parsed"):
        t = getattr(entry, attr, None)
        if t:
            try:
                dt = _dt.datetime(*t[:6], tzinfo=_dt.timezone.utc)
                return dt.isoformat()
            except Exception:
                pass
    # fallback
    for attr in ("published", "updated"):
        s = getattr(entry, attr, None)
        if s:
            return _clean_text(str(s))
    return None


def _fetch_feed(url: str) -> feedparser.FeedParserDict:
    resp = requests.get(
        url,
        timeout=HTTP_TIMEOUT_SECONDS,
        headers={"User-Agent": USER_AGENT, "Accept": "application/rss+xml,application/atom+xml,application/xml,text/xml,*/*"},
    )
    resp.raise_for_status()
    return feedparser.parse(resp.content)


def _load_from_rss(source: Source, max_items: int) -> List[Dict[str, Any]]:
    cache_key = f"rss::{source.url}::{max_items}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return cached

    parsed = _fetch_feed(source.url)
    items: List[Dict[str, Any]] = []

    for entry in (parsed.entries or [])[: max_items * 2]:
        title = _clean_text(getattr(entry, "title", "") or "")
        link = _clean_text(getattr(entry, "link", "") or "")
        summary = _clean_text(getattr(entry, "summary", "") or getattr(entry, "description", "") or "")
        published = _parse_entry_date(entry)

        if not title or not link:
            continue

        items.append(
            {
                "sourceId": source.id,
                "sourceName": source.name,
                "title": title,
                "link": link,
                "published": published,
                "summary": summary,
            }
        )
        if len(items) >= max_items:
            break

    _cache_set(cache_key, items)
    return items


def _matches_query(item: Dict[str, Any], query: str) -> bool:
    if not query:
        return True
    q = query.strip().lower()
    hay = " ".join(
        [
            str(item.get("title", "")),
            str(item.get("summary", "")),
            str(item.get("sourceName", "")),
        ]
    ).lower()
    return q in hay


def _matches_money_keywords(item: Dict[str, Any]) -> bool:
    text = " ".join([str(item.get("title", "")), str(item.get("summary", ""))]).lower()
    keywords = [
        "scholarship",
        "grant",
        "fellowship",
        "stipend",
        "tuition",
        "financial aid",
        "bursary",
        "award",
        "funding",
    ]
    return any(k in text for k in keywords)


INDEX_HTML = r"""
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>Personal Scholarship Loader</title>
    <style>
      :root {
        --bg: #0b1220;
        --panel: #121b2f;
        --muted: #8ea0c6;
        --text: #e8eefc;
        --accent: #7aa2ff;
        --accent2: #66e3c4;
        --border: rgba(255,255,255,0.10);
        --danger: #ff6b6b;
        --shadow: 0 10px 30px rgba(0,0,0,.35);
      }
      * { box-sizing: border-box; }
      body {
        margin: 0;
        font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial, "Apple Color Emoji", "Segoe UI Emoji";
        background: radial-gradient(1200px 700px at 20% 0%, rgba(122,162,255,0.25), transparent 55%),
                    radial-gradient(1100px 700px at 90% 15%, rgba(102,227,196,0.18), transparent 60%),
                    var(--bg);
        color: var(--text);
      }
      a { color: var(--accent); text-decoration: none; }
      a:hover { text-decoration: underline; }
      .wrap { max-width: 1120px; margin: 0 auto; padding: 28px 18px 60px; }
      .top {
        display: flex;
        gap: 14px;
        align-items: flex-start;
        justify-content: space-between;
        flex-wrap: wrap;
        margin-bottom: 14px;
      }
      .title {
        display: grid;
        gap: 6px;
      }
      h1 { font-size: 22px; margin: 0; letter-spacing: 0.2px; }
      .sub { color: var(--muted); font-size: 13px; line-height: 1.35; max-width: 760px; }
      .grid {
        display: grid;
        grid-template-columns: 1.1fr 0.9fr;
        gap: 14px;
        align-items: start;
      }
      @media (max-width: 980px) {
        .grid { grid-template-columns: 1fr; }
      }
      .card {
        background: linear-gradient(180deg, rgba(255,255,255,0.04), rgba(255,255,255,0.02));
        border: 1px solid var(--border);
        border-radius: 14px;
        box-shadow: var(--shadow);
        overflow: hidden;
      }
      .card .hd {
        padding: 14px 14px 10px;
        border-bottom: 1px solid var(--border);
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
      }
      .card .hd strong { font-size: 13px; letter-spacing: 0.3px; text-transform: uppercase; color: rgba(232,238,252,0.9); }
      .card .bd { padding: 14px; }
      .row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
      @media (max-width: 620px) {
        .row { grid-template-columns: 1fr; }
      }
      label { display: grid; gap: 6px; font-size: 12px; color: rgba(232,238,252,0.85); }
      input, textarea, select {
        width: 100%;
        padding: 10px 10px;
        border-radius: 10px;
        border: 1px solid var(--border);
        background: rgba(18,27,47,0.75);
        color: var(--text);
        outline: none;
      }
      textarea { min-height: 92px; resize: vertical; }
      .btns { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
      button {
        appearance: none;
        border: 1px solid var(--border);
        background: rgba(255,255,255,0.06);
        color: var(--text);
        padding: 9px 11px;
        border-radius: 10px;
        cursor: pointer;
        font-weight: 600;
      }
      button.primary {
        border-color: rgba(122,162,255,0.45);
        background: linear-gradient(180deg, rgba(122,162,255,0.25), rgba(122,162,255,0.12));
      }
      button.good {
        border-color: rgba(102,227,196,0.55);
        background: linear-gradient(180deg, rgba(102,227,196,0.18), rgba(102,227,196,0.10));
      }
      button.danger {
        border-color: rgba(255,107,107,0.55);
        background: linear-gradient(180deg, rgba(255,107,107,0.18), rgba(255,107,107,0.10));
      }
      button:disabled { opacity: 0.55; cursor: not-allowed; }
      .meta { color: var(--muted); font-size: 12px; }
      .pill {
        display: inline-flex;
        gap: 8px;
        align-items: center;
        border: 1px solid var(--border);
        padding: 8px 10px;
        border-radius: 999px;
        background: rgba(0,0,0,0.12);
        color: rgba(232,238,252,0.9);
        font-size: 12px;
      }
      .pill code { color: rgba(232,238,252,0.85); }
      .table {
        width: 100%;
        border-collapse: collapse;
      }
      .table th, .table td {
        border-bottom: 1px solid var(--border);
        padding: 10px 8px;
        vertical-align: top;
        font-size: 13px;
      }
      .table th { text-align: left; font-size: 12px; color: rgba(232,238,252,0.78); text-transform: uppercase; letter-spacing: 0.3px; }
      .muted { color: var(--muted); }
      .small { font-size: 12px; }
      .twoCol { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
      @media (max-width: 900px) {
        .twoCol { grid-template-columns: 1fr; }
      }
      .kbd {
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
        font-size: 12px;
        border: 1px solid var(--border);
        padding: 1px 6px;
        border-radius: 7px;
        background: rgba(0,0,0,0.18);
      }
      .note {
        border-left: 3px solid rgba(122,162,255,0.6);
        padding: 10px 12px;
        background: rgba(122,162,255,0.08);
        border-radius: 10px;
        color: rgba(232,238,252,0.90);
        line-height: 1.4;
      }
      .warn {
        border-left: 3px solid rgba(255,107,107,0.6);
        padding: 10px 12px;
        background: rgba(255,107,107,0.08);
        border-radius: 10px;
        color: rgba(232,238,252,0.90);
        line-height: 1.4;
      }
      .divider { height: 1px; background: var(--border); margin: 12px 0; }
      .srcList { display: grid; gap: 8px; }
      .srcItem {
        display: flex;
        gap: 10px;
        align-items: flex-start;
        justify-content: space-between;
        border: 1px solid var(--border);
        padding: 10px 10px;
        border-radius: 12px;
        background: rgba(0,0,0,0.10);
      }
      .srcItem label { margin: 0; display: flex; gap: 10px; align-items: flex-start; cursor: pointer; }
      .srcItem input { width: auto; margin-top: 2px; }
      .srcName { font-weight: 700; font-size: 13px; }
      .srcUrl { color: var(--muted); font-size: 12px; word-break: break-all; }
      .rightTools { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; justify-content: flex-end; }
      .tag { font-size: 11px; color: rgba(232,238,252,0.75); border: 1px solid var(--border); padding: 3px 7px; border-radius: 999px; }
      .status { white-space: nowrap; }
    </style>
  </head>
  <body>
    <div class="wrap">
      <div class="top">
        <div class="title">
          <h1>Personal Scholarship Loader</h1>
          <div class="sub">
            Click <b>Load scholarships</b> to fetch listings into one place. This runs locally on your computer.
            Use the <b>Autofill bookmarklet</b> to fill common application fields on external scholarship sites.
          </div>
        </div>
        <div class="rightTools">
          <span class="pill">Local time: <code id="clock"></code></span>
          <span class="pill">Last load: <code id="lastLoad">—</code></span>
          <span class="pill status" id="statusPill">Ready</span>
        </div>
      </div>

      <div class="grid">
        <div class="card">
          <div class="hd">
            <strong>Scholarship sources</strong>
            <div class="btns">
              <button id="btnLoad" class="primary">Load scholarships</button>
              <button id="btnExport" class="good" disabled>Export CSV</button>
              <button id="btnClear" class="danger" disabled>Clear list</button>
            </div>
          </div>
          <div class="bd">
            <div class="row">
              <label>
                Search filter (optional)
                <input id="query" placeholder="e.g., nursing, STEM, single mom, veteran, Texas..." />
              </label>
              <label>
                Max items per source
                <select id="maxItems">
                  <option value="10">10</option>
                  <option value="20" selected>20</option>
                  <option value="40">40</option>
                  <option value="80">80</option>
                </select>
              </label>
            </div>
            <div style="margin-top:10px; display:flex; gap:10px; align-items:center; flex-wrap:wrap">
              <label style="display:flex; gap:10px; align-items:center">
                <input id="moneyOnly" type="checkbox" checked style="width:auto" />
                Scholarship / grant / funding only (recommended)
              </label>
            </div>
            <div class="divider"></div>
            <div class="srcList" id="sources"></div>
            <div class="divider"></div>
            <div id="errorsBox" class="warn small" style="display:none"></div>
            <div id="errorsDivider" class="divider" style="display:none"></div>
            <div class="note small">
              <b>Tip:</b> RSS sources are the most reliable in a browser-based loader. Some large scholarship portals block automated scraping.
              If a source errors, uncheck it or replace it with an RSS feed you trust.
            </div>
          </div>
        </div>

        <div class="card">
          <div class="hd">
            <strong>Application helper (save profile + autofill)</strong>
            <div class="btns">
              <button id="btnSaveProfile" class="good">Save profile</button>
              <button id="btnCopyProfile">Copy profile JSON</button>
            </div>
          </div>
          <div class="bd">
            <div class="twoCol">
              <label>
                First name
                <input id="firstName" autocomplete="given-name" />
              </label>
              <label>
                Last name
                <input id="lastName" autocomplete="family-name" />
              </label>
            </div>
            <div class="twoCol" style="margin-top:10px">
              <label>
                Email
                <input id="email" autocomplete="email" />
              </label>
              <label>
                Phone
                <input id="phone" autocomplete="tel" />
              </label>
            </div>
            <div class="twoCol" style="margin-top:10px">
              <label>
                Address line 1
                <input id="address1" autocomplete="address-line1" />
              </label>
              <label>
                City
                <input id="city" autocomplete="address-level2" />
              </label>
            </div>
            <div class="twoCol" style="margin-top:10px">
              <label>
                State
                <input id="state" autocomplete="address-level1" />
              </label>
              <label>
                ZIP
                <input id="zip" autocomplete="postal-code" />
              </label>
            </div>
            <div style="margin-top:10px">
              <label>
                Short “about me” / reusable blurb (optional)
                <textarea id="about"></textarea>
              </label>
            </div>
            <div class="divider"></div>
            <div class="note small">
              <b>Autofill bookmarklet:</b> drag this link to your bookmarks bar, then open any scholarship application page and click it.
              It tries to fill common fields (name/email/phone/address) using your saved profile.
            </div>
            <div style="margin-top:10px; display:flex; gap:10px; flex-wrap:wrap; align-items:center">
              <a id="bookmarklet" class="pill" href="#">Autofill Applications</a>
              <button id="btnCopyBookmarklet">Copy bookmarklet link</button>
            </div>
            <div class="warn small" style="margin-top:10px">
              <b>Important:</b> Some sites prevent autofill scripts or use complex forms. This is “best effort” and won’t bypass captchas, logins, or identity checks.
            </div>
          </div>
        </div>
      </div>

      <div class="card" style="margin-top:14px">
        <div class="hd">
          <strong>Results</strong>
          <div class="meta" id="resultsMeta">0 items</div>
        </div>
        <div class="bd" style="padding: 0">
          <div style="overflow:auto">
            <table class="table">
              <thead>
                <tr>
                  <th style="min-width:140px">Source</th>
                  <th style="min-width:260px">Scholarship / Post</th>
                  <th style="min-width:150px">Published</th>
                  <th style="min-width:420px">Summary</th>
                </tr>
              </thead>
              <tbody id="rows">
                <tr><td colspan="4" class="muted" style="padding:14px">Nothing loaded yet.</td></tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div style="margin-top:14px" class="meta">
        Running locally. Server time (UTC): <span id="serverTime"></span>
      </div>
    </div>

    <script>
      const $ = (sel) => document.querySelector(sel);
      const $$ = (sel) => Array.from(document.querySelectorAll(sel));

      const LS_PROFILE_KEY = "scholarship_profile_v1";
      const LS_LAST_ITEMS_KEY = "scholarship_last_items_v1";

      function setStatus(text, kind = "ok") {
        const pill = $("#statusPill");
        pill.textContent = text;
        pill.style.borderColor =
          kind === "bad" ? "rgba(255,107,107,0.55)" :
          kind === "work" ? "rgba(122,162,255,0.55)" :
          "rgba(102,227,196,0.45)";
        pill.style.background =
          kind === "bad" ? "linear-gradient(180deg, rgba(255,107,107,0.18), rgba(255,107,107,0.10))" :
          kind === "work" ? "linear-gradient(180deg, rgba(122,162,255,0.25), rgba(122,162,255,0.12))" :
          "linear-gradient(180deg, rgba(102,227,196,0.18), rgba(102,227,196,0.10))";
      }

      function download(filename, text) {
        const a = document.createElement("a");
        a.setAttribute("href", "data:text/plain;charset=utf-8," + encodeURIComponent(text));
        a.setAttribute("download", filename);
        document.body.appendChild(a);
        a.click();
        a.remove();
      }

      function toCsv(items) {
        const esc = (v) => {
          const s = (v ?? "").toString().replace(/"/g, '""');
          return `"${s}"`;
        };
        const header = ["source", "title", "link", "published", "summary"].join(",");
        const rows = items.map(it => [it.sourceName, it.title, it.link, it.published ?? "", it.summary ?? ""].map(esc).join(","));
        return [header, ...rows].join("\n");
      }

      function setRows(items) {
        const body = $("#rows");
        body.innerHTML = "";
        if (!items.length) {
          body.innerHTML = '<tr><td colspan="4" class="muted" style="padding:14px">No results.</td></tr>';
          $("#resultsMeta").textContent = "0 items";
          $("#btnExport").disabled = true;
          $("#btnClear").disabled = true;
          return;
        }
        for (const it of items) {
          const tr = document.createElement("tr");
          const published = it.published ? it.published : "—";
          const summary = (it.summary || "").slice(0, 280) + ((it.summary || "").length > 280 ? "…" : "");
          tr.innerHTML = `
            <td><div class="small"><b>${escapeHtml(it.sourceName)}</b></div></td>
            <td>
              <div><a href="${escapeAttr(it.link)}" target="_blank" rel="noreferrer noopener"><b>${escapeHtml(it.title)}</b></a></div>
              <div class="muted small"><a href="${escapeAttr(it.link)}" target="_blank" rel="noreferrer noopener">${escapeHtml(it.link)}</a></div>
            </td>
            <td class="small">${escapeHtml(published)}</td>
            <td class="small">${escapeHtml(summary)}</td>
          `;
          body.appendChild(tr);
        }
        $("#resultsMeta").textContent = `${items.length} item${items.length === 1 ? "" : "s"}`;
        $("#btnExport").disabled = false;
        $("#btnClear").disabled = false;
      }

      function setErrors(errors) {
        const box = $("#errorsBox");
        const div = $("#errorsDivider");
        if (!errors || !errors.length) {
          box.style.display = "none";
          div.style.display = "none";
          box.textContent = "";
          return;
        }
        const lines = errors.map(e => `• ${e.sourceId}: ${e.error}`).join("\\n");
        box.style.display = "block";
        div.style.display = "block";
        box.textContent = "Some sources failed to load:\\n" + lines;
      }

      function escapeHtml(s) {
        return (s ?? "").toString()
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#039;");
      }
      function escapeAttr(s) { return escapeHtml(s); }

      async function apiJson(url, opts) {
        const res = await fetch(url, opts);
        if (!res.ok) {
          const txt = await res.text().catch(() => "");
          throw new Error(`HTTP ${res.status} ${res.statusText}: ${txt}`.slice(0, 400));
        }
        return await res.json();
      }

      function getSelectedSources() {
        return $$("#sources input[type=checkbox]").filter(x => x.checked).map(x => x.value);
      }

      function renderSources(sources) {
        const root = $("#sources");
        root.innerHTML = "";
        for (const s of sources) {
          const div = document.createElement("div");
          div.className = "srcItem";
          div.innerHTML = `
            <label>
              <input type="checkbox" value="${escapeAttr(s.id)}" checked />
              <div>
                <div class="srcName">${escapeHtml(s.name)}</div>
                <div class="srcUrl">${escapeHtml(s.url)}</div>
              </div>
            </label>
            <div style="display:flex; gap:8px; align-items:center; flex-wrap:wrap; justify-content:flex-end">
              <span class="tag">${escapeHtml(s.kind.toUpperCase())}</span>
            </div>
          `;
          root.appendChild(div);
        }
      }

      function loadProfile() {
        try {
          const raw = localStorage.getItem(LS_PROFILE_KEY);
          if (!raw) return;
          const p = JSON.parse(raw);
          $("#firstName").value = p.firstName || "";
          $("#lastName").value = p.lastName || "";
          $("#email").value = p.email || "";
          $("#phone").value = p.phone || "";
          $("#address1").value = p.address1 || "";
          $("#city").value = p.city || "";
          $("#state").value = p.state || "";
          $("#zip").value = p.zip || "";
          $("#about").value = p.about || "";
        } catch {}
      }

      function getProfile() {
        return {
          firstName: $("#firstName").value.trim(),
          lastName: $("#lastName").value.trim(),
          email: $("#email").value.trim(),
          phone: $("#phone").value.trim(),
          address1: $("#address1").value.trim(),
          city: $("#city").value.trim(),
          state: $("#state").value.trim(),
          zip: $("#zip").value.trim(),
          about: $("#about").value.trim(),
          updatedAt: new Date().toISOString(),
        };
      }

      function saveProfile() {
        const p = getProfile();
        localStorage.setItem(LS_PROFILE_KEY, JSON.stringify(p, null, 2));
        setStatus("Profile saved", "ok");
        refreshBookmarklet();
      }

      function bookmarkletJs(profilePayload) {
        // Best-effort matching common field names/ids/placeholders.
        // Runs in the context of the scholarship application page.
        return `
          (function(){
            try {
              var p = JSON.parse(decodeURIComponent("${"${"}profilePayload{"}"}"));
              var pairs = [
                {k:"firstName", rx: /(first|given)[-_\\s]?name|fname|firstName/i},
                {k:"lastName",  rx: /(last|family|sur)[-_\\s]?name|lname|lastName/i},
                {k:"email",     rx: /e[-_\\s]?mail|email/i},
                {k:"phone",     rx: /phone|mobile|cell/i},
                {k:"address1",  rx: /address(?!.*2)|street|addr1|address1/i},
                {k:"city",      rx: /city|town/i},
                {k:"state",     rx: /state|province|region/i},
                {k:"zip",       rx: /zip|postal/i},
              ];
              function labelFor(el) {
                var id = el.getAttribute("id");
                if (!id) return "";
                var lab = document.querySelector('label[for="'+CSS.escape(id)+'"]');
                return lab ? (lab.textContent || "") : "";
              }
              function scoreMatch(el, rx) {
                var parts = [
                  el.getAttribute("name") || "",
                  el.getAttribute("id") || "",
                  el.getAttribute("placeholder") || "",
                  labelFor(el),
                  el.getAttribute("aria-label") || "",
                ].join(" ");
                return rx.test(parts);
              }
              var filled = 0;
              var els = Array.prototype.slice.call(document.querySelectorAll("input, textarea, select"));
              els.forEach(function(el){
                if (el.disabled || el.readOnly) return;
                var type = (el.getAttribute("type") || "").toLowerCase();
                if (type === "password" || type === "file") return;
                pairs.forEach(function(pair){
                  if (!p[pair.k]) return;
                  if (!scoreMatch(el, pair.rx)) return;
                  if (el.tagName.toLowerCase() === "select") {
                    // Try to choose option containing the value (works for state dropdowns sometimes).
                    var val = String(p[pair.k]).toLowerCase();
                    var opts = Array.prototype.slice.call(el.options || []);
                    var best = opts.find(function(o){ return String(o.value||"").toLowerCase() === val; })
                           || opts.find(function(o){ return String(o.text||"").toLowerCase() === val; })
                           || opts.find(function(o){ return String(o.text||"").toLowerCase().indexOf(val) >= 0; });
                    if (best) { el.value = best.value; el.dispatchEvent(new Event("change", {bubbles:true})); filled++; }
                    return;
                  }
                  el.focus();
                  el.value = p[pair.k];
                  el.dispatchEvent(new Event("input", {bubbles:true}));
                  el.dispatchEvent(new Event("change", {bubbles:true}));
                  filled++;
                });
              });
              alert("Autofill complete (best effort). Fields touched: " + filled);
            } catch (e) {
              alert("Autofill failed: " + (e && e.message ? e.message : e));
            }
          })();
        `.replace(/\\s+/g, " ").trim();
      }

      function refreshBookmarklet() {
        const payload = encodeURIComponent(JSON.stringify(getProfile()));
        const js = bookmarkletJs(payload);
        const href = "javascript:" + encodeURIComponent(js);
        $("#bookmarklet").setAttribute("href", href);
      }

      function loadLastItems() {
        try {
          const raw = localStorage.getItem(LS_LAST_ITEMS_KEY);
          if (!raw) return;
          const items = JSON.parse(raw);
          if (Array.isArray(items)) setRows(items);
        } catch {}
      }

      async function loadSources() {
        const data = await apiJson("/api/sources");
        renderSources(data.sources);
      }

      async function loadScholarships() {
        const sourceIds = getSelectedSources();
        if (!sourceIds.length) {
          setStatus("Select at least 1 source", "bad");
          return;
        }
        setStatus("Loading…", "work");
        $("#btnLoad").disabled = true;
        try {
          const query = $("#query").value.trim();
          const maxItems = parseInt($("#maxItems").value, 10) || 20;
          const scholarshipOnly = $("#moneyOnly").checked;
          const data = await apiJson("/api/load", {
            method: "POST",
            headers: {"Content-Type":"application/json"},
            body: JSON.stringify({ sourceIds, query, maxItems, scholarshipOnly }),
          });
          setRows(data.items);
          setErrors(data.errors);
          localStorage.setItem(LS_LAST_ITEMS_KEY, JSON.stringify(data.items));
          $("#lastLoad").textContent = new Date().toLocaleString();
          const errCount = (data.errors || []).length;
          setStatus(errCount ? `Loaded ${data.items.length} items (${errCount} source errors)` : `Loaded ${data.items.length} items`, errCount ? "work" : "ok");
        } catch (e) {
          console.error(e);
          setStatus(String(e && e.message ? e.message : e).slice(0, 60), "bad");
        } finally {
          $("#btnLoad").disabled = false;
        }
      }

      function clearList() {
        localStorage.removeItem(LS_LAST_ITEMS_KEY);
        setRows([]);
        setStatus("Cleared", "ok");
      }

      async function copyText(text) {
        try {
          await navigator.clipboard.writeText(text);
          setStatus("Copied", "ok");
        } catch {
          // fallback
          const ta = document.createElement("textarea");
          ta.value = text;
          document.body.appendChild(ta);
          ta.select();
          document.execCommand("copy");
          ta.remove();
          setStatus("Copied", "ok");
        }
      }

      function wire() {
        $("#btnLoad").addEventListener("click", loadScholarships);
        $("#btnClear").addEventListener("click", clearList);
        $("#btnExport").addEventListener("click", () => {
          const raw = localStorage.getItem(LS_LAST_ITEMS_KEY) || "[]";
          const items = JSON.parse(raw);
          const csv = toCsv(Array.isArray(items) ? items : []);
          download(`scholarships_${new Date().toISOString().slice(0,10)}.csv`, csv);
        });
        $("#btnSaveProfile").addEventListener("click", saveProfile);
        $("#btnCopyProfile").addEventListener("click", () => copyText(JSON.stringify(getProfile(), null, 2)));
        $("#btnCopyBookmarklet").addEventListener("click", () => copyText($("#bookmarklet").getAttribute("href")));
      }

      async function boot() {
        wire();
        loadProfile();
        refreshBookmarklet();
        loadLastItems();
        await loadSources();
        const health = await apiJson("/api/health");
        $("#serverTime").textContent = health.serverTimeUtc;
        setInterval(() => $("#clock").textContent = new Date().toLocaleString(), 400);
      }

      boot().catch((e) => {
        console.error(e);
        setStatus("Failed to start UI", "bad");
      });
    </script>
  </body>
</html>
"""


@app.get("/api/health")
def health() -> Any:
    return jsonify({"ok": True, "serverTimeUtc": _now_iso()})


@app.get("/api/sources")
def sources() -> Any:
    return jsonify(
        {
            "sources": [
                {"id": s.id, "name": s.name, "kind": s.kind, "url": s.url}
                for s in SOURCES
            ]
        }
    )


@app.post("/api/load")
def load() -> Any:
    payload = request.get_json(silent=True) or {}
    source_ids = payload.get("sourceIds") or []
    query = _clean_text(payload.get("query") or "")
    scholarship_only = bool(payload.get("scholarshipOnly", True))
    max_items = payload.get("maxItems")
    try:
        max_items_int = int(max_items) if max_items is not None else 20
    except Exception:
        max_items_int = 20
    max_items_int = max(1, min(200, max_items_int))

    allowed = {s.id: s for s in SOURCES}
    chosen = [allowed[sid] for sid in source_ids if sid in allowed]
    if not chosen:
        return jsonify({"error": "No valid sources selected"}), 400

    items: List[Dict[str, Any]] = []
    errors: List[Dict[str, str]] = []

    for s in chosen:
        try:
            if s.kind == "rss":
                items.extend(_load_from_rss(s, max_items=max_items_int))
            else:
                errors.append({"sourceId": s.id, "error": f"Unsupported source kind: {s.kind}"})
        except Exception as e:
            errors.append({"sourceId": s.id, "error": str(e)})

    # Filter + de-dupe by link
    seen = set()
    filtered: List[Dict[str, Any]] = []
    for it in items:
        link = it.get("link") or ""
        if not link or link in seen:
            continue
        if scholarship_only and not _matches_money_keywords(it):
            continue
        if not _matches_query(it, query):
            continue
        seen.add(link)
        filtered.append(it)

    # Newest-ish first (ISO strings sort ok for real ISO; mixed strings fallback)
    def sort_key(x: Dict[str, Any]) -> str:
        p = x.get("published") or ""
        return str(p)

    filtered.sort(key=sort_key, reverse=True)

    return jsonify({"items": filtered, "errors": errors, "loadedAtUtc": _now_iso()})


@app.get("/")
def index() -> Any:
    return render_template_string(INDEX_HTML)


def main() -> None:
    # Local-only: bind to 127.0.0.1
    app.run(host="127.0.0.1", port=5000, debug=True)


if __name__ == "__main__":
    main()

