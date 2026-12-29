#!/usr/bin/env python3
"""VISION PC 1.2.0 - PC version of the VISION assistant (mobile VISION 8.13.0 parity).

Pure Python 3 standard library. Local server on 127.0.0.1 only, HUD in the
browser. API keys live ONLY in data/config.json on this PC, entered by the
user in the app (API section). They are never part of this package and are
only sent to the provider the user picked.

New in 1.1.0: Pilot PC - a Skydive-style computer-control mode. It takes a
screenshot, asks a vision model (user's own provider/key from the API
section) for ONE JSON action at a time, executes it on Windows via
ctypes/Win32 (no third-party packages) and logs every step. STOP button,
Escape key and the top-left-corner failsafe stop it; sensitive actions
(send/delete/pay/...) wait for the user's confirmation; moving the mouse
pauses it. A dry-run mode only plans and logs, without touching the PC.
"""
import json, os, sys, time, uuid, webbrowser, threading, socket
import base64, ctypes, struct, zlib, re, html as _html, subprocess, platform
import urllib.request, urllib.error, urllib.parse
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, unquote

VERSION = "1.4.0"
BASE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(BASE, "web")
DATA = os.path.join(BASE, "data")
CONFIG = os.path.join(DATA, "config.json")
MEMORY = os.path.join(DATA, "memory.json")
PORT = 8770
PIDFILE = os.path.join(DATA, "vision.pid")
os.makedirs(DATA, exist_ok=True)

# ---------------------------------------------------------------- providers
# Same providers, endpoints and default models as mobile VISION (AiProviders).
PROVIDERS = {
    "openrouter": {
        "name": "OpenRouter", "tier": "free",
        "base": "https://openrouter.ai/api/v1", "kind": "openai",
        "model": "openrouter/free",
        "models": ["openrouter/free", "google/gemma-4-31b-it:free",
                   "nvidia/nemotron-3-ultra-550b-a55b:free",
                   "nvidia/nemotron-3.5-lightning:free", "liquid/lfm-3-1.7b:free"],
        "guide_en": "Get a key at openrouter.ai (Keys -> Create Key). Free models have limits, so they rotate with other free providers.",
        "guide_sk": "Kluc ziskas na openrouter.ai (Keys -> Create Key). Free modely maju limity, preto sa striedaju s ostatnymi free providermi.",
    },
    "nvidia": {
        "name": "NVIDIA", "tier": "free",
        "base": "https://integrate.api.nvidia.com/v1", "kind": "openai",
        "model": "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
        "models": ["nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
                   "nvidia/nemotron-3.5-lightning-30b-a3b",
                   "nvidia/nemotron-3.5-super-vl-120b-a12b",
                   "nvidia/nemotron-3-ultra-550b-a55b",
                   "nvidia/nemotron-3-nano-30b-a3b",
                   "nvidia/llama-3.3-nemotron-super-49b-v1.5"],
        "guide_en": "Get a key at build.nvidia.com (sign in, pick a model, Get API Key).",
        "guide_sk": "Kluc ziskas na build.nvidia.com (prihlas sa, vyber model, Get API Key).",
    },
    "google": {
        "name": "Google Gemini", "tier": "free",
        "base": "https://generativelanguage.googleapis.com/v1beta", "kind": "gemini",
        "model": "gemini-flash-lite-latest",
        "models": ["gemini-flash-lite-latest", "gemini-3.5-flash-lite",
                   "gemini-3.8-flash", "gemini-3.6-flash"],
        "guide_en": "Use your Google AI Studio API key. Billing and limits depend on your Google project.",
        "guide_sk": "Pouzij API kluc z Google AI Studio. Cena a limity zavisia od tvojho Google projektu.",
    },
    "groq": {
        "name": "Groq (Free tier)", "tier": "free",
        "base": "https://api.groq.com/openai/v1", "kind": "openai",
        "model": "openai/gpt-oss-120b",
        "models": ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"],
        "guide_en": "Groq has a free plan with per-model limits; exceeding a limit returns 429. Get a key at console.groq.com.",
        "guide_sk": "Groq ma bezplatny plan s limitmi podla modelu; po prekroceni vrati 429. Kluc ziskas na console.groq.com.",
    },
    "cloudflare": {
        "name": "Cloudflare Workers AI", "tier": "paid",
        "base": "https://api.cloudflare.com/client/v4", "kind": "cloudflare",
        "model": "@cf/meta/llama-3.1-8b-instruct",
        "models": ["@cf/meta/llama-3.1-8b-instruct", "@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                   "@cf/qwen/qwen2.5-coder-32b-instruct"],
        "guide_en": "Requires an Account ID and an API token with Workers AI Read + Edit. 10,000 Neurons/day free; above that it is metered. Stays off until you enable it.",
        "guide_sk": "Vyzaduje Account ID a API token s opravneniami Workers AI Read + Edit. 10 000 Neurons denne zadarmo; nad limit sa uctuje spotreba. Ostane vypnuty, kym ho nezapnes.",
    },
    "claude": {
        "name": "Claude", "tier": "paid",
        "base": "https://api.anthropic.com/v1", "kind": "claude",
        "model": "claude-sonnet-5-6",
        "models": ["claude-sonnet-5-6", "claude-opus-5-6", "claude-sonnet-5-5",
                   "claude-haiku-5-5", "claude-opus-5-5", "claude-fable-5-2"],
        "guide_en": "Paid. Get a key at console.anthropic.com (API Keys). In Auto mode it is tried after the free options.",
        "guide_sk": "Plateny. Kluc ziskas na console.anthropic.com (API Keys). V rezime Auto sa skusi az po free moznostiach.",
    },
    "openai": {
        "name": "OpenAI", "tier": "paid",
        "base": "https://api.openai.com/v1", "kind": "openai",
        "model": "gpt-6-luna",
        "models": ["gpt-6.3-astra", "gpt-6.2-sol", "gpt-6.1-terra", "gpt-6-luna",
                   "gpt-5-mini", "gpt-5", "gpt-4o-mini"],
        "guide_en": "Paid. Get a key at platform.openai.com (API keys). In Auto mode it is tried after the free options.",
        "guide_sk": "Plateny. Kluc ziskas na platform.openai.com (API keys). V rezime Auto sa skusi az po free moznostiach.",
    },
    "custom": {
        "name": "Another AI (Custom)", "tier": "custom",
        "base": "", "kind": "openai",
        "model": "",
        "models": [],
        "guide_en": "Any service with an OpenAI-style address (.../v1). Price depends on the service, so it runs only while enabled.",
        "guide_sk": "Lubovolna sluzba s OpenAI-style adresou (.../v1). Cena podla sluzby, preto bezi len ked je zapnuta.",
    },
}
# Auto router order: FREE FIRST (as on mobile), then metered/paid, then custom.
AUTO_ORDER = ["openrouter", "nvidia", "google", "groq",
              "cloudflare", "claude", "openai", "custom"]
FREE_IDS = ["openrouter", "nvidia", "google", "groq"]

DEFAULT_SETTINGS = {
    "ui_lang": "en",          # EN is the base language, SK optional
    "user_name": "",          # neutral by default - no name until the user sets one
    "voice_lang": "sk-SK",
    "speak_answers": True,
    "voice_rate": 1.0,
}

SYSTEM_EN = ("You are VISION, an Autonomous Intelligence System - a personal AI "
             "assistant. Be intelligent, calm, polite, precise and independent, "
             "with a dry touch of humour. Admit what you do not know. Answer in "
             "the language the user writes in.")
SYSTEM_SK = ("Si VISION, autonomny inteligentny system - osobny AI asistent. "
             "Bud inteligentny, pokojny, zdvorily, presny a samostatny, s jemnym "
             "suchym humorom. Priznej, co nevies. Odpovedaj v jazyku, ktorym "
             "pouztivatel pise (slovencina bez diakritiky je v poriadku).")

# ------------------------------------------------------------------- storage
_lock = threading.Lock()

def _load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def _save_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, path)

def load_config():
    cfg = _load_json(CONFIG, {})
    cfg.setdefault("keys", {})        # provider_id -> api key (local only!)
    cfg.setdefault("accounts", {})    # provider_id -> extra id (cloudflare account id)
    cfg.setdefault("enabled", {})     # provider_id -> bool
    cfg.setdefault("models", {})      # provider_id -> chosen model
    cfg.setdefault("custom_base", "")
    cfg.setdefault("connections", {})  # connection_id -> {field: value}
    cfg.setdefault("settings", dict(DEFAULT_SETTINGS))
    for k, v in DEFAULT_SETTINGS.items():
        cfg["settings"].setdefault(k, v)
    return cfg

def save_config(cfg):
    with _lock:
        _save_json(CONFIG, cfg)

def load_memory():
    mem = _load_json(MEMORY, {"facts": []})
    mem.setdefault("facts", [])
    return mem

def save_memory(mem):
    with _lock:
        _save_json(MEMORY, mem)

def provider_enabled(cfg, pid):
    """Free providers are on by default (they still need a key); metered/paid
    and custom stay off until the user enables them - same rule as on mobile."""
    if pid in cfg["enabled"]:
        return bool(cfg["enabled"][pid])
    return PROVIDERS[pid]["tier"] == "free"

def provider_model(cfg, pid):
    return cfg["models"].get(pid) or PROVIDERS[pid]["model"]

def provider_base(cfg, pid):
    if pid == "custom":
        return (cfg.get("custom_base") or "").rstrip("/")
    return PROVIDERS[pid]["base"]

# ------------------------------------------------------------------ http out
def http_json(url, payload=None, headers=None, timeout=90, method=None):
    data = None
    hdrs = {"Content-Type": "application/json", "User-Agent": "VISION-PC/1.1"}
    if headers:
        hdrs.update(headers)
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        method = method or "POST"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method or "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, json.loads(r.read().decode("utf-8", "replace"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:600]
        try:
            parsed = json.loads(body)
        except Exception:
            parsed = {"raw": body}
        return e.code, parsed
    except Exception as e:
        return 0, {"error": str(e)}

def err_text(status, body):
    if isinstance(body, dict):
        err = body.get("error")
        if isinstance(err, dict) and err.get("message"):
            return "HTTP %s: %s" % (status, err["message"])
        if isinstance(err, str):
            return "HTTP %s: %s" % (status, err)
        if body.get("raw"):
            return "HTTP %s: %s" % (status, body["raw"][:200])
    return "HTTP %s" % status

# ------------------------------------------------------------- provider calls
def call_openai_style(cfg, pid, messages, model):
    key = cfg["keys"].get(pid, "")
    base = provider_base(cfg, pid)
    if not base:
        return None, "No endpoint address set."
    headers = {}
    if key:
        headers["Authorization"] = "Bearer " + key
    if pid == "openrouter":
        headers["X-Title"] = "VISION PC"
    status, body = http_json(base + "/chat/completions",
                             {"model": model, "messages": messages}, headers)
    if status == 200:
        try:
            return body["choices"][0]["message"]["content"], None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

def call_gemini(cfg, pid, messages, model):
    key = cfg["keys"].get(pid, "")
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    contents = []
    for m in messages:
        if m["role"] == "system":
            continue
        contents.append({"role": "model" if m["role"] == "assistant" else "user",
                         "parts": [{"text": m["content"]}]})
    payload = {"contents": contents}
    if system:
        payload["systemInstruction"] = {"parts": [{"text": system}]}
    url = "%s/models/%s:generateContent" % (PROVIDERS[pid]["base"], model)
    status, body = http_json(url, payload, {"x-goog-api-key": key})
    if status == 200:
        try:
            parts = body["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts), None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

def call_claude(cfg, pid, messages, model):
    key = cfg["keys"].get(pid, "")
    system = "\n".join(m["content"] for m in messages if m["role"] == "system")
    msgs = [{"role": m["role"], "content": m["content"]}
            for m in messages if m["role"] in ("user", "assistant")]
    payload = {"model": model, "max_tokens": 2048, "messages": msgs}
    if system:
        payload["system"] = system
    status, body = http_json(PROVIDERS[pid]["base"] + "/messages", payload,
                             {"x-api-key": key, "anthropic-version": "2023-06-01"})
    if status == 200:
        try:
            return "".join(b.get("text", "") for b in body["content"]), None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

def call_cloudflare(cfg, pid, messages, model):
    key = cfg["keys"].get(pid, "")
    account = cfg["accounts"].get(pid, "")
    if not account:
        return None, "Cloudflare Account ID is missing."
    url = "%s/accounts/%s/ai/run/%s" % (PROVIDERS[pid]["base"], account, model)
    status, body = http_json(url, {"messages": messages},
                             {"Authorization": "Bearer " + key})
    if status == 200:
        try:
            return body["result"]["response"], None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

CALLERS = {"openai": call_openai_style, "gemini": call_gemini,
           "claude": call_claude, "cloudflare": call_cloudflare}

def call_provider(cfg, pid, messages, model=None):
    model = model or provider_model(cfg, pid)
    return CALLERS[PROVIDERS[pid]["kind"]](cfg, pid, messages, model)

# ------------------------------------------------- vision calls (for Pilot)
# Same providers as chat, but the user message carries a PNG screenshot.
# Cloudflare Workers AI is not used for vision here (its simple /ai/run
# payload in this app is text-only), so the Pilot router skips it.
def call_openai_style_vision(cfg, pid, prompt, img_b64, model):
    key = cfg["keys"].get(pid, "")
    base = provider_base(cfg, pid)
    if not base:
        return None, "No endpoint address set."
    content = [{"type": "text", "text": prompt}]
    if img_b64:
        content.append({"type": "image_url", "image_url":
                        {"url": "data:image/png;base64," + img_b64}})
    headers = {}
    if key:
        headers["Authorization"] = "Bearer " + key
    if pid == "openrouter":
        headers["X-Title"] = "VISION PC"
    status, body = http_json(base + "/chat/completions",
                             {"model": model,
                              "messages": [{"role": "user", "content": content}]},
                             headers)
    if status == 200:
        try:
            return body["choices"][0]["message"]["content"], None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

def call_gemini_vision(cfg, pid, prompt, img_b64, model):
    key = cfg["keys"].get(pid, "")
    parts = [{"text": prompt}]
    if img_b64:
        parts.append({"inline_data": {"mime_type": "image/png", "data": img_b64}})
    url = "%s/models/%s:generateContent" % (PROVIDERS[pid]["base"], model)
    status, body = http_json(url, {"contents": [{"parts": parts}]},
                             {"x-goog-api-key": key})
    if status == 200:
        try:
            parts = body["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts), None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

def call_claude_vision(cfg, pid, prompt, img_b64, model):
    key = cfg["keys"].get(pid, "")
    content = [{"type": "text", "text": prompt}]
    if img_b64:
        content.append({"type": "image", "source": {
            "type": "base64", "media_type": "image/png", "data": img_b64}})
    payload = {"model": model, "max_tokens": 1024,
               "messages": [{"role": "user", "content": content}]}
    status, body = http_json(PROVIDERS[pid]["base"] + "/messages", payload,
                             {"x-api-key": key, "anthropic-version": "2023-06-01"})
    if status == 200:
        try:
            return "".join(b.get("text", "") for b in body["content"]), None
        except Exception:
            return None, "Unexpected response shape."
    return None, err_text(status, body)

VISION_CALLERS = {"openai": call_openai_style_vision,
                  "gemini": call_gemini_vision,
                  "claude": call_claude_vision}

def route_vision(cfg, prompt, img_b64, want_provider=None):
    """Pilot's model router: FREE FIRST order like chat, but only providers
    whose API kind can take an image. The model is the one the user picked
    for that provider in the API section - it should be a vision model."""
    order = [want_provider] if want_provider in PROVIDERS else AUTO_ORDER
    tried = []
    for pid in order:
        if not provider_enabled(cfg, pid):
            tried.append({"provider": pid, "ok": False, "error": "disabled"})
            continue
        if not cfg["keys"].get(pid):
            tried.append({"provider": pid, "ok": False, "error": "no key"})
            continue
        kind = PROVIDERS[pid]["kind"]
        if kind not in VISION_CALLERS:
            tried.append({"provider": pid, "ok": False,
                          "error": "vision not supported for this provider"})
            continue
        model = provider_model(cfg, pid)
        reply, err = VISION_CALLERS[kind](cfg, pid, prompt, img_b64, model)
        if reply:
            return {"reply": reply, "provider": pid, "model": model,
                    "tried": tried}
        tried.append({"provider": pid, "model": model, "ok": False,
                      "error": err or "empty reply"})
    return {"error": "no_vision_provider", "tried": tried}

def list_models(cfg, pid):
    """Best-effort live model catalog, mirroring mobile ProviderModelDiscovery."""
    key = cfg["keys"].get(pid, "")
    kind = PROVIDERS[pid]["kind"]
    if kind == "gemini":
        status, body = http_json(PROVIDERS[pid]["base"] + "/models?pageSize=1000",
                                 headers={"x-goog-api-key": key}, method="GET")
        if status == 200:
            return [m["name"].replace("models/", "") for m in body.get("models", [])], None
        return None, err_text(status, body)
    if kind == "claude":
        status, body = http_json(PROVIDERS[pid]["base"] + "/models?limit=1000",
                                 headers={"x-api-key": key,
                                          "anthropic-version": "2023-06-01"}, method="GET")
        if status == 200:
            return [m["id"] for m in body.get("data", [])], None
        return None, err_text(status, body)
    if kind == "cloudflare":
        account = cfg["accounts"].get(pid, "")
        if not account:
            return None, "Cloudflare Account ID is missing."
        url = "%s/accounts/%s/ai/models/search" % (PROVIDERS[pid]["base"], account)
        status, body = http_json(url, headers={"Authorization": "Bearer " + key}, method="GET")
        if status == 200:
            return [m["name"] for m in body.get("result", [])], None
        return None, err_text(status, body)
    base = provider_base(cfg, pid)
    if not base:
        return None, "No endpoint address set."
    headers = {"Authorization": "Bearer " + key} if key else {}
    status, body = http_json(base + "/models", headers=headers, method="GET")
    if status == 200:
        return [m["id"] for m in body.get("data", [])], None
    return None, err_text(status, body)

# -------------------------------------------------------------------- router
def build_messages(cfg, history, user_text):
    lang = cfg["settings"].get("ui_lang", "en")
    system = SYSTEM_SK if lang == "sk" else SYSTEM_EN
    name = (cfg["settings"].get("user_name") or "").strip()
    if name:
        system += "\nThe user's name is %s." % name
    mem = load_memory()
    if mem["facts"]:
        facts = "\n".join("- " + f["text"] for f in mem["facts"])
        system += ("\nKnown facts about the user (long-term memory):\n" + facts)
    msgs = [{"role": "system", "content": system}]
    for m in history[-20:]:
        if m.get("role") in ("user", "assistant") and m.get("content"):
            msgs.append({"role": m["role"], "content": m["content"]})
    msgs.append({"role": "user", "content": user_text})
    return msgs

# Provider health: after 3 transient failures in a row a provider is
# skipped for a cooling-off period (60 s, doubling per repeat), so Auto
# does not keep burning time on a provider that is down. A success
# resets the counter. Same idea as mobile VISION's ModelHealth.
MODEL_HEALTH = {}
_TRANSIENT = ("timeout", "timed out", "429", "500", "502", "503", "504",
              "connection", "temporarily", "rate limit", "overloaded")


def _health_skip(pid):
    h = MODEL_HEALTH.get(pid)
    return bool(h) and time.time() < h.get("open_until", 0)


def _health_record(pid, ok, err=""):
    h = MODEL_HEALTH.setdefault(pid, {"fails": 0, "open_until": 0,
                                      "opens": 0})
    if ok:
        h.update({"fails": 0, "open_until": 0, "opens": 0})
        return
    if not any(w in (err or "").lower() for w in _TRANSIENT):
        return  # permanent errors (bad key, quota) are not a breaker case
    h["fails"] += 1
    if h["fails"] >= 3:
        h["opens"] += 1
        h["open_until"] = time.time() + 60 * (2 ** min(4, h["opens"] - 1))
        h["fails"] = 0


def route_chat(cfg, history, user_text, mode, want_provider, want_model):
    """Auto = FREE FIRST with fallback (simple, functional version of the
    mobile router): try each enabled provider that has a key, in order,
    and move on when one fails. Manual mode tries only the chosen one."""
    messages = build_messages(cfg, history, user_text)
    if mode == "manual" and want_provider in PROVIDERS:
        order = [want_provider]
    else:
        order = AUTO_ORDER
    tried = []
    for pid in order:
        if not provider_enabled(cfg, pid):
            tried.append({"provider": pid, "ok": False, "error": "disabled"})
            continue
        if not cfg["keys"].get(pid):
            tried.append({"provider": pid, "ok": False, "error": "no key"})
            continue
        if pid == "custom" and not provider_base(cfg, pid):
            tried.append({"provider": pid, "ok": False, "error": "no endpoint"})
            continue
        if _health_skip(pid):
            tried.append({"provider": pid, "ok": False,
                          "error": "circuit open (recent failures)"})
            continue
        model = want_model if (mode == "manual" and want_provider == pid) else None
        model = model or provider_model(cfg, pid)
        t0 = time.time()
        reply, err = call_provider(cfg, pid, messages, model)
        ms = int((time.time() - t0) * 1000)
        if reply:
            _health_record(pid, True)
            tried.append({"provider": pid, "model": model, "ok": True, "ms": ms})
            return {"reply": reply, "provider": pid,
                    "provider_name": PROVIDERS[pid]["name"],
                    "model": model, "tried": tried}
        _health_record(pid, False, err or "")
        tried.append({"provider": pid, "model": model, "ok": False,
                      "error": err or "empty reply", "ms": ms})
    return {"error": "no_provider", "tried": tried}

# ------------------------------------------------------- web + PC tools
# The Agent's senses: VISION can search and read the web itself and look
# into this PC (files, folders, processes, system). Pure stdlib.
_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                     "AppleWebKit/537.36 (KHTML, like Gecko) "
                     "Chrome/120.0 Safari/537.36"}


def _fetch_text(url, timeout=25, limit=400000):
    req = urllib.request.Request(url, headers=_UA)
    with urllib.request.build_opener().open(req, timeout=timeout) as r:
        raw = r.read(limit)
        ctype = r.headers.get_content_charset() or "utf-8"
    return raw.decode(ctype, "replace")


def _strip_html(h):
    h = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", _html.unescape(h)).strip()


def web_search(query, n=6):
    """DuckDuckGo Lite search - no API key needed."""
    url = ("https://lite.duckduckgo.com/lite/?q="
           + urllib.parse.quote(query))
    h = _fetch_text(url)
    out = []
    pairs = re.findall(
        r"<a[^>]+href=\"([^\"]+)\"[^>]*class='result-link'[^>]*>(.*?)</a>"
        r"(.*?)</tr>", h, re.S)
    for href, title, rest in pairs:
        m = re.search(r"uddg=([^&]+)", href)
        real = urllib.parse.unquote(m.group(1)) if m else href
        snip = re.search(r"class='result-snippet'[^>]*>(.*?)</td>",
                         rest, re.S)
        out.append({"title": _strip_html(title), "url": real,
                    "snippet": _strip_html(snip.group(1)) if snip else ""})
        if len(out) >= n:
            break
    return out


def read_page(url, limit=8000):
    if not re.match(r"^https?://", url or ""):
        raise ValueError("only http/https URLs")
    return _strip_html(_fetch_text(url))[:limit]


def _user_dirs():
    home = os.path.expanduser("~")
    dirs = [home]
    for sub in ("Documents", "Downloads", "Desktop", "Dokumenty",
                    "Stiahnuté", "Plocha"):
        p = os.path.join(home, sub)
        if os.path.isdir(p):
            dirs.append(p)
    return dirs


def file_search(name, limit=20):
    name = (name or "").lower().strip()
    if not name:
        return []
    out = []
    for base in _user_dirs():
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            if root[len(base):].count(os.sep) > 3:
                dirs[:] = []
            for fn in files:
                if name in fn.lower():
                    out.append(os.path.join(root, fn))
                    if len(out) >= limit:
                        return out
    return out


_TEXT_EXT = (".txt", ".md", ".json", ".csv", ".log", ".py", ".js", ".html",
             ".xml", ".ini", ".yaml", ".yml", ".sk", ".srt")


def read_file(path, limit=6000):
    home = os.path.expanduser("~")
    ap = os.path.abspath(path)
    if not ap.startswith(os.path.abspath(home)):
        raise ValueError("file is outside the user folder")
    if not ap.lower().endswith(_TEXT_EXT):
        raise ValueError("only text files can be read")
    with open(ap, "r", encoding="utf-8", errors="replace") as f:
        return f.read(limit)


def list_dir(path=""):
    home = os.path.expanduser("~")
    ap = os.path.abspath(path or home)
    if not ap.startswith(os.path.abspath(home)):
        raise ValueError("folder is outside the user folder")
    items = sorted(os.listdir(ap))
    return {"path": ap,
            "items": [{"name": i,
                       "dir": os.path.isdir(os.path.join(ap, i))}
                      for i in items[:200]]}


def processes(limit=40):
    try:
        if sys.platform.startswith("win"):
            out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"],
                                 capture_output=True, text=True,
                                 timeout=15).stdout
            names = [l.split('","')[0].strip('"') for l in
                     out.splitlines() if l.strip()]
        else:
            out = subprocess.run(["ps", "-eo", "comm="], capture_output=True,
                                 text=True, timeout=15).stdout
            names = [l.strip() for l in out.splitlines() if l.strip()]
        seen, res = set(), []
        for nm in names:
            if nm not in seen:
                seen.add(nm)
                res.append(nm)
            if len(res) >= limit:
                break
        return res
    except Exception as e:
        return ["(unavailable: %s)" % e]


def open_target(target):
    """Open a website or an app on this PC. Windows does the real work;
    elsewhere this honestly raises."""
    t = (target or "").strip()
    if re.match(r"^https?://", t):
        webbrowser.open(t)
        return "opened " + t
    if not sys.platform.startswith("win"):
        raise PilotUnsupported("Opening apps works on Windows only.")
    apps = {"notepad": "notepad.exe", "poznamkovy blok": "notepad.exe",
            "calculator": "calc.exe", "kalkulacka": "calc.exe",
            "explorer": "explorer.exe", "prieskumnik": "explorer.exe",
            "paint": "mspaint.exe", "skicak": "mspaint.exe",
            "cmd": "cmd.exe", "terminal": "cmd.exe",
            "settings": "ms-settings:", "nastavenia": "ms-settings:"}
    exe = apps.get(t.lower())
    if exe:
        os.startfile(exe)  # noqa: S606 - fixed allowlist only
        return "opened " + t
    if t.lower().endswith(".exe") and os.path.exists(t):
        os.startfile(t)  # noqa: S606 - user-named existing path
        return "opened " + t
    raise ValueError("unknown app (allowlist: notepad, calculator, "
                     "explorer, paint, cmd, settings, or a URL)")


AGENT_DIR = os.path.join(DATA, "agent")
os.makedirs(AGENT_DIR, exist_ok=True)


def write_note(text):
    fn = time.strftime("note-%Y%m%d-%H%M%S.txt")
    p = os.path.join(AGENT_DIR, fn)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text or "")
    return p


# ------------------------------------------------------------ connections
# App connections the user creates inside VISION (section Pripojenia).
# Credentials live only in data/config.json on this PC, entered by the
# user, and are only sent to that service. Each connection has a real
# Test and at least one Agent tool.
def _conn_cfg(cfg, cid):
    return (cfg.get("connections") or {}).get(cid) or {}


def _svc_json(method, url, headers=None, payload=None, timeout=30):
    return http_json(url, payload=payload, headers=headers or {},
                     timeout=timeout, method=method)


def conn_test(cfg, cid):
    c = _conn_cfg(cfg, cid)
    try:
        if cid == "github":
            tok = c.get("token", "")
            if not tok:
                return {"ok": False, "error": "no token"}
            s, r = _svc_json("GET", "https://api.github.com/user",
                             {"Authorization": "Bearer " + tok,
                              "Accept": "application/vnd.github+json"})
            if s == 200:
                return {"ok": True, "detail": "@" + r.get("login", "")}
            return {"ok": False, "error": err_text(s, r)}
        if cid == "telegram":
            tok = c.get("token", "")
            if not tok:
                return {"ok": False, "error": "no token"}
            s, r = _svc_json("GET", "https://api.telegram.org/bot%s/getMe"
                             % tok)
            if s == 200 and r.get("ok"):
                return {"ok": True,
                        "detail": "@" + r["result"].get("username", "")}
            return {"ok": False, "error": str(r.get("description", s))}
        if cid == "discord":
            wh = c.get("webhook", "")
            if not wh:
                return {"ok": False, "error": "no webhook"}
            s, r = _svc_json("GET", wh)
            if s == 200:
                return {"ok": True, "detail": r.get("name", "webhook")}
            return {"ok": False, "error": err_text(s, r)}
        if cid == "notion":
            tok = c.get("token", "")
            if not tok:
                return {"ok": False, "error": "no token"}
            s, r = _svc_json("POST", "https://api.notion.com/v1/search",
                             {"Authorization": "Bearer " + tok,
                              "Notion-Version": "2022-06-28"},
                             {"page_size": 1})
            if s == 200:
                return {"ok": True, "detail": "search OK"}
            return {"ok": False, "error": err_text(s, r)}
        if cid == "todoist":
            tok = c.get("token", "")
            if not tok:
                return {"ok": False, "error": "no token"}
            s, r = _svc_json("GET", "https://api.todoist.com/api/v1/tasks",
                             {"Authorization": "Bearer " + tok})
            if s == 200:
                n = len(r.get("results", r) if isinstance(r, dict) else r)
                return {"ok": True, "detail": "%d tasks" % n}
            return {"ok": False, "error": err_text(s, r)}
        if cid == "home_assistant":
            base, tok = c.get("url", "").rstrip("/"), c.get("token", "")
            if not base or not tok:
                return {"ok": False, "error": "no url/token"}
            s, r = _svc_json("GET", base + "/api/",
                             {"Authorization": "Bearer " + tok})
            if s == 200:
                return {"ok": True, "detail": r.get("message", "API OK")}
            return {"ok": False, "error": err_text(s, r)}
        if cid == "spotify":
            cidv, sec = c.get("client_id", ""), c.get("client_secret", "")
            if not cidv or not sec:
                return {"ok": False, "error": "no client id/secret"}
            body = urllib.parse.urlencode(
                {"grant_type": "client_credentials"}).encode()
            req = urllib.request.Request(
                "https://accounts.spotify.com/api/token", data=body,
                method="POST")
            req.add_header("Authorization", "Basic " + base64.b64encode(
                (cidv + ":" + sec).encode()).decode())
            req.add_header("Content-Type",
                           "application/x-www-form-urlencoded")
            try:
                with urllib.request.build_opener().open(
                        req, timeout=30) as resp:
                    json.loads(resp.read())
                return {"ok": True, "detail": "token OK (search only)"}
            except urllib.error.HTTPError as e:
                return {"ok": False, "error": "HTTP %d" % e.code}
        return {"ok": False, "error": "unknown connection"}
    except Exception as e:
        return {"ok": False, "error": str(e)}


CONNECTIONS = [
    {"id": "github", "name": "GitHub",
     "fields": [("token", "Personal access token")],
     "guide_en": "github.com > Settings > Developer settings > Personal access tokens. The token stays only on this PC.",
     "guide_sk": "github.com > Settings > Developer settings > Personal access tokens. Token zostáva len na tomto PC."},
    {"id": "telegram", "name": "Telegram (bot)",
     "fields": [("token", "Bot token"), ("chat_id", "Chat ID")],
     "guide_en": "Create a bot with @BotFather, paste its token; chat_id is your chat with the bot (get it from @userinfobot).",
     "guide_sk": "Bota vytvor cez @BotFather a vlož jeho token; chat_id je tvoj chat s botom (zistíš cez @userinfobot)."},
    {"id": "discord", "name": "Discord (webhook)",
     "fields": [("webhook", "Webhook URL")],
     "guide_en": "Server Settings > Integrations > Webhooks > New Webhook, copy its URL.",
     "guide_sk": "Nastavenia servera > Integrácie > Webhooky > Nový webhook, skopíruj jeho URL."},
    {"id": "notion", "name": "Notion",
     "fields": [("token", "Integration token")],
     "guide_en": "notion.so/my-integrations > New integration; share pages with it. Agent can search them.",
     "guide_sk": "notion.so/my-integrations > Nová integrácia; stránky s ňou zdieľaj. Agent ich vie prehľadávať."},
    {"id": "todoist", "name": "Todoist",
     "fields": [("token", "API token")],
     "guide_en": "Todoist > Settings > Integrations > Developer > API token.",
     "guide_sk": "Todoist > Nastavenia > Integrácie > Developer > API token."},
    {"id": "home_assistant", "name": "Home Assistant",
     "fields": [("url", "URL (http://homeassistant.local:8123)"),
                ("token", "Long-lived access token")],
     "guide_en": "Your HA profile > Security > Long-lived access tokens. Agent can read device states.",
     "guide_sk": "Tvoj HA profil > Bezpečnosť > Dlhodobé prístupové tokeny. Agent vie čítať stavy zariadení."},
    {"id": "spotify", "name": "Spotify (search)",
     "fields": [("client_id", "Client ID"),
                ("client_secret", "Client Secret")],
     "guide_en": "developer.spotify.com/dashboard > Create app. Search only - playback needs full OAuth, not included.",
     "guide_sk": "developer.spotify.com/dashboard > Create app. Len vyhľadávanie - prehrávanie potrebuje plné OAuth, to tu nie je."},
]


def conn_tool(cfg, cid, action, arg):
    """One real action per connection, used by the Agent."""
    c = _conn_cfg(cfg, cid)
    if cid == "github" and action == "repos":
        s, r = _svc_json("GET", "https://api.github.com/user/repos"
                         "?per_page=20&sort=updated",
                         {"Authorization": "Bearer " + c.get("token", ""),
                          "Accept": "application/vnd.github+json"})
        if s != 200:
            return "GitHub error: " + err_text(s, r)
        return "\n".join("- %s (%s)" % (x["full_name"],
                                        x.get("language") or "-")
                         for x in r) or "(no repos)"
    if cid == "github" and action == "issues":
        s, r = _svc_json("GET", "https://api.github.com/issues"
                         "?per_page=20&state=open",
                         {"Authorization": "Bearer " + c.get("token", ""),
                          "Accept": "application/vnd.github+json"})
        if s != 200:
            return "GitHub error: " + err_text(s, r)
        return "\n".join("- %s: %s" % (x["repository"]["full_name"],
                                       x["title"]) for x in r) \
            or "(no open issues)"
    if cid == "notion" and action == "search":
        s, r = _svc_json("POST", "https://api.notion.com/v1/search",
                         {"Authorization": "Bearer " + c.get("token", ""),
                          "Notion-Version": "2022-06-28"},
                         {"query": arg, "page_size": 10})
        if s != 200:
            return "Notion error: " + err_text(s, r)
        out = []
        for x in r.get("results", []):
            props = x.get("properties") or {}
            title = ""
            for v in props.values():
                if v.get("type") == "title" and v.get("title"):
                    title = "".join(t.get("plain_text", "")
                                    for t in v["title"])
            out.append("- " + (title or x.get("object", "page")))
        return "\n".join(out) or "(nothing found)"
    if cid == "todoist" and action == "tasks":
        s, r = _svc_json("GET", "https://api.todoist.com/api/v1/tasks",
                         {"Authorization": "Bearer " + c.get("token", "")})
        if s != 200:
            return "Todoist error: " + err_text(s, r)
        items = r.get("results", r) if isinstance(r, dict) else r
        return "\n".join("- " + x.get("content", "") for x in items[:30]) \
            or "(no tasks)"
    if cid == "home_assistant" and action == "states":
        s, r = _svc_json("GET", c.get("url", "").rstrip("/") + "/api/states",
                         {"Authorization": "Bearer " + c.get("token", "")})
        if s != 200:
            return "Home Assistant error: " + err_text(s, r)
        out = ["- %s = %s" % (x["entity_id"], x.get("state"))
               for x in r if not arg or arg in x["entity_id"]]
        return "\n".join(out[:40]) or "(no states)"
    if cid == "telegram" and action == "send":
        s, r = _svc_json("POST", "https://api.telegram.org/bot%s/sendMessage"
                         % c.get("token", ""),
                         {}, {"chat_id": c.get("chat_id", ""), "text": arg})
        return "sent" if s == 200 and r.get("ok") \
            else "Telegram error: " + str(r.get("description", s))
    if cid == "discord" and action == "send":
        s, r = _svc_json("POST", c.get("webhook", ""), {},
                         {"content": arg[:1900]})
        return "sent" if s in (200, 204) else "Discord error HTTP %d" % s
    if cid == "spotify" and action == "search":
        body = urllib.parse.urlencode(
            {"grant_type": "client_credentials"}).encode()
        req = urllib.request.Request(
            "https://accounts.spotify.com/api/token", data=body,
            method="POST")
        req.add_header("Authorization", "Basic " + base64.b64encode(
            (c.get("client_id", "") + ":" + c.get("client_secret", "")
             ).encode()).decode())
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
        try:
            with urllib.request.build_opener().open(req, timeout=30) as resp:
                tok = json.loads(resp.read())["access_token"]
        except Exception as e:
            return "Spotify auth error: %s" % e
        s, r = _svc_json("GET", "https://api.spotify.com/v1/search?type="
                         "track&limit=10&q=" + urllib.parse.quote(arg),
                         {"Authorization": "Bearer " + tok})
        if s != 200:
            return "Spotify error: " + err_text(s, r)
        return "\n".join("- %s - %s" % (
            ", ".join(a["name"] for a in x["artists"]), x["name"])
            for x in r["tracks"]["items"]) or "(nothing found)"
    return "unknown connection action"


# ------------------------------------------------------------------ agent
# The Agent thinks and acts: it gets the task, picks ONE tool at a time
# (JSON, like Pilot), sees the result and continues until it answers.
# Sending/opening actions wait for the user's confirmation.
AGENT = {"status": "idle", "task": "", "step": 0, "max_steps": 12,
         "answer": "", "steps": [], "pending": None, "provider": None,
         "model": None, "started": None}
AGENT_RT = {"stop": False, "decision": None, "thread": None}
_agent_lock = threading.Lock()

AGENT_PROMPT = (
    "You are the Agent inside VISION PC. You can use tools on this PC "
    "and the web. Reply with ONLY one JSON object per step.\n"
    "Tools:\n"
    "{\"tool\":\"web_search\",\"query\":\"...\"}\n"
    "{\"tool\":\"read_page\",\"url\":\"https://...\"}\n"
    "{\"tool\":\"file_search\",\"name\":\"part of file name\"}\n"
    "{\"tool\":\"read_file\",\"path\":\"full path from file_search\"}\n"
    "{\"tool\":\"list_dir\",\"path\":\"folder or empty for home\"}\n"
    "{\"tool\":\"processes\"}\n"
    "{\"tool\":\"sysinfo\"}\n"
    "{\"tool\":\"open\",\"target\":\"https://... or app name\"} "
    "(opens on the PC, user confirms)\n"
    "{\"tool\":\"write_note\",\"text\":\"...\"} (saves a note for the user)\n"
    "{\"tool\":\"conn\",\"connection\":\"github\",\"action\":\"repos\"} "
    "- connection tools: github repos/issues, notion search (arg), "
    "todoist tasks, home_assistant states (arg = filter), spotify "
    "search (arg), telegram send (arg, user confirms), discord send "
    "(arg, user confirms). Use only connections listed as configured.\n"
    "{\"tool\":\"done\",\"answer\":\"final answer with sources\"}\n"
    "Work step by step. When you have enough, answer done. Answer in "
    "the user's language.")


def _agent_set(**kw):
    with _agent_lock:
        AGENT.update(kw)


def _agent_log(kind, text):
    with _agent_lock:
        AGENT["steps"].append({"n": len(AGENT["steps"]) + 1, "kind": kind,
                               "text": text, "ts": int(time.time())})


def _agent_wait_decision(timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if AGENT_RT["stop"]:
            return {"decision": "stop"}
        d = AGENT_RT.get("decision")
        if d:
            AGENT_RT["decision"] = None
            return d
        time.sleep(0.25)
    return {"decision": "skip"}


def _route_agent_model(cfg, messages):
    for pid in AUTO_ORDER:
        if not provider_enabled(cfg, pid) or not cfg["keys"].get(pid):
            continue
        if pid == "custom" and not provider_base(cfg, pid):
            continue
        if _health_skip(pid):
            continue
        reply, err = call_provider(cfg, pid, messages,
                                   provider_model(cfg, pid))
        if reply:
            _health_record(pid, True)
            return reply, pid, provider_model(cfg, pid)
        _health_record(pid, False, err or "")
    return None, None, None


def _fake_agent_reply(step, task):
    seq = [{"tool": "web_search", "query": task},
           {"tool": "done", "answer": "Simulated agent answer."}]
    return json.dumps(seq[min(step, len(seq) - 1)])


def _agent_tool(cfg, a):
    tool = a.get("tool")
    if tool == "web_search":
        res = web_search(a.get("query", ""), 6)
        return "\n".join("%d. %s\n%s\n%s" % (i + 1, r["title"], r["url"],
                                             r["snippet"])
                         for i, r in enumerate(res)) or "(no results)"
    if tool == "read_page":
        return read_page(a.get("url", ""))
    if tool == "file_search":
        return "\n".join(file_search(a.get("name", ""))) or "(not found)"
    if tool == "read_file":
        return read_file(a.get("path", ""))
    if tool == "list_dir":
        d = list_dir(a.get("path", ""))
        return d["path"] + "\n" + "\n".join(
            ("[dir] " if i["dir"] else "") + i["name"] for i in d["items"])
    if tool == "processes":
        return "\n".join(processes())
    if tool == "sysinfo":
        return "%s %s, Python %s, host %s, CPU %s" % (
            platform.system(), platform.release(),
            sys.version.split()[0], socket.gethostname(),
            platform.machine())
    if tool == "write_note":
        return "note saved: " + write_note(a.get("text", ""))
    if tool == "conn":
        return conn_tool(cfg, a.get("connection", ""), a.get("action", ""),
                         a.get("arg", ""))
    raise ValueError("unknown tool: %s" % tool)


_AGENT_CONFIRM_TOOLS = ("open",)
_AGENT_CONFIRM_CONN = (("telegram", "send"), ("discord", "send"))


def _agent_run(simulate):
    cfg = load_config()
    task = AGENT["task"]
    configured = [cid for cid, *_ in
                  [(c["id"],) for c in CONNECTIONS]
                  if any(_conn_cfg(cfg, cid).values())]
    system = AGENT_PROMPT + "\nConfigured connections: " + (
        ", ".join(configured) if configured else "(none)")
    name = (cfg["settings"].get("user_name") or "").strip()
    if name:
        system += "\nThe user's name is %s." % name
    mem = load_memory()
    if mem["facts"]:
        system += "\nKnown facts:\n" + "\n".join(
            "- " + f["text"] for f in mem["facts"])
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": task}]
    step = 0
    try:
        while step < AGENT["max_steps"]:
            if AGENT_RT["stop"]:
                _agent_log("info", "Stopped by user.")
                _agent_set(status="stopped", pending=None)
                return
            if simulate:
                raw = _fake_agent_reply(step, task)
                _agent_set(provider="simulated", model="fake")
            else:
                raw, pid, model = _route_agent_model(cfg, messages)
                if raw is None:
                    # No AI key: still useful - direct web search.
                    _agent_log("info", "No AI provider configured - "
                                       "running a direct web search.")
                    res = web_search(task, 6)
                    lines = ["%s\n%s\n%s" % (r["title"], r["url"],
                                             r["snippet"]) for r in res]
                    page = ""
                    if res:
                        try:
                            page = read_page(res[0]["url"], 3000)
                        except Exception:
                            page = ""
                    _agent_set(status="done", pending=None,
                               answer=("\n\n".join(lines)
                                       + ("\n\n---\n" + page if page
                                          else ""))
                               or "(no results)")
                    return
                _agent_set(provider=pid, model=model)
            messages.append({"role": "assistant", "content": raw})
            try:
                a = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
            except Exception:
                messages.append({"role": "user", "content":
                                 "That was not valid JSON. Reply with "
                                 "ONE JSON tool object only."})
                step += 1
                _agent_set(step=step)
                continue
            tool = a.get("tool")
            if tool == "done":
                _agent_log("done", a.get("answer", "")[:200])
                _agent_set(status="done", pending=None,
                           answer=a.get("answer", ""))
                return
            needs_confirm = tool in _AGENT_CONFIRM_TOOLS or (
                tool == "conn" and (a.get("connection"),
                                    a.get("action")) in _AGENT_CONFIRM_CONN)
            if needs_confirm:
                _agent_set(status="paused_confirm",
                           pending={"tool": tool, "action": a})
                _agent_log("confirm", "Needs confirmation: %s %s"
                           % (tool, a.get("target") or a.get("arg", "")))
                d = _agent_wait_decision()
                _agent_set(pending=None)
                if d.get("decision") != "approve":
                    _agent_log("info", "Skipped by user.")
                    messages.append({"role": "user", "content":
                                     "User skipped that action. Continue "
                                     "differently or finish."})
                    _agent_set(status="running")
                    step += 1
                    _agent_set(step=step)
                    continue
                _agent_set(status="running")
            try:
                if tool == "open":
                    result = open_target(a.get("target", ""))
                else:
                    result = _agent_tool(cfg, a)
            except Exception as e:
                result = "ERROR: %s" % e
            _agent_log("tool", "%s -> %s" % (tool, str(result)[:300]))
            messages.append({"role": "user", "content":
                             "Tool result (%s):\n%s" % (tool,
                                                         str(result)[:6000])})
            step += 1
            _agent_set(step=step)
        _agent_set(status="done", pending=None,
                   answer="(step limit reached)")
    except Exception as e:
        _agent_log("error", "Agent crashed: %s" % e)
        _agent_set(status="error", pending=None, answer=str(e))


# ------------------------------------------------ Pilot PC: desktop layer
# Real screen/mouse/keyboard control is Windows-only and done purely with
# ctypes/Win32 - no third-party packages. On other systems every function
# raises PilotUnsupported, so the planning loop and dry-run still work.
class PilotUnsupported(Exception):
    pass

def _is_windows():
    return sys.platform.startswith("win")

def _user32():
    if not _is_windows():
        raise PilotUnsupported("Desktop control is available on Windows only.")
    return ctypes.windll.user32

def _gdi32():
    if not _is_windows():
        raise PilotUnsupported("Desktop control is available on Windows only.")
    return ctypes.windll.gdi32

def desktop_size():
    u = _user32()
    return u.GetSystemMetrics(0), u.GetSystemMetrics(1)

class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

def desktop_cursor():
    u = _user32()
    p = _POINT()
    if not u.GetCursorPos(ctypes.byref(p)):
        raise PilotUnsupported("GetCursorPos failed.")
    return int(p.x), int(p.y)

def _png_rgb(rgb, w, h):
    """Minimal PNG encoder (stdlib zlib) for RGB pixel bytes."""
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff))
    stride = w * 3
    raw = b"".join(b"\x00" + rgb[y * stride:(y + 1) * stride] for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

def desktop_screenshot_png(max_w=1280):
    """Primary-monitor screenshot as PNG bytes.
    Returns (png, shot_w, shot_h, real_w, real_h); the shot is downscaled
    to at most max_w px wide (GDI StretchBlt), coordinates of the model
    refer to the shot, the caller maps them back to the real resolution."""
    u, g = _user32(), _gdi32()
    real_w, real_h = u.GetSystemMetrics(0), u.GetSystemMetrics(1)
    scale = min(1.0, max_w / float(real_w)) if real_w else 1.0
    w, h = max(1, int(real_w * scale)), max(1, int(real_h * scale))
    hdc_screen = u.GetDC(0)
    hdc_mem = g.CreateCompatibleDC(hdc_screen)
    hbmp = g.CreateCompatibleBitmap(hdc_screen, w, h)
    g.SelectObject(hdc_mem, hbmp)
    try:
        g.SetStretchBltMode(hdc_mem, 4)  # HALFTONE
        ok = g.StretchBlt(hdc_mem, 0, 0, w, h, hdc_screen, 0, 0,
                          real_w, real_h, 0x00CC0020 | 0x40000000)

        class BITMAPINFOHEADER(ctypes.Structure):
            _fields_ = [("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32),
                        ("biHeight", ctypes.c_int32), ("biPlanes", ctypes.c_uint16),
                        ("biBitCount", ctypes.c_uint16),
                        ("biCompression", ctypes.c_uint32),
                        ("biSizeImage", ctypes.c_uint32),
                        ("biXPelsPerMeter", ctypes.c_int32),
                        ("biYPelsPerMeter", ctypes.c_int32),
                        ("biClrUsed", ctypes.c_uint32),
                        ("biClrImportant", ctypes.c_uint32)]
        bmi = BITMAPINFOHEADER()
        bmi.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.biWidth = w
        bmi.biHeight = -h  # top-down
        bmi.biPlanes = 1
        bmi.biBitCount = 32
        buf = ctypes.create_string_buffer(w * h * 4)
        got = g.GetDIBits(hdc_mem, hbmp, 0, h, buf, ctypes.byref(bmi), 0)
    finally:
        g.DeleteObject(hbmp)
        g.DeleteDC(hdc_mem)
        u.ReleaseDC(0, hdc_screen)
    if not ok or not got:
        raise PilotUnsupported("Screen capture failed.")
    raw = buf.raw  # BGRA, top-down
    rgb = bytearray(w * h * 3)
    rgb[0::3] = raw[2::4]
    rgb[1::3] = raw[1::4]
    rgb[2::3] = raw[0::4]
    return _png_rgb(bytes(rgb), w, h), w, h, real_w, real_h

def desktop_click(x, y, double=False):
    u = _user32()
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.06)
    for _ in range(2 if double else 1):
        u.mouse_event(0x0002, 0, 0, 0, 0)  # left down
        time.sleep(0.05)
        u.mouse_event(0x0004, 0, 0, 0, 0)  # left up
        time.sleep(0.09)

def desktop_scroll(amount):
    """amount: wheel notches, positive = scroll down."""
    u = _user32()
    u.mouse_event(0x0800, 0, 0, ctypes.c_uint32(-120 * int(amount)).value, 0)

class _KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_uint32), ("time", ctypes.c_uint32),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]

class _INPUTUNION(ctypes.Union):
    _fields_ = [("ki", _KEYBDINPUT)]

class _INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_uint32), ("u", _INPUTUNION)]

def _send_unicode(ch, up=False):
    u = _user32()
    inp = _INPUT()
    inp.type = 1  # INPUT_KEYBOARD
    inp.u.ki.wVk = 0
    inp.u.ki.wScan = ord(ch)
    inp.u.ki.dwFlags = 0x0004 | (0x0002 if up else 0)  # UNICODE | KEYUP
    u.SendInput(1, ctypes.byref(inp), ctypes.sizeof(_INPUT))

def desktop_type(text):
    for ch in str(text):
        if ch == "\n":
            desktop_key("enter")
            continue
        if ch == "\t":
            desktop_key("tab")
            continue
        _send_unicode(ch)
        _send_unicode(ch, up=True)
        time.sleep(0.004)

_VK = {"enter": 0x0D, "return": 0x0D, "tab": 0x09, "esc": 0x1B,
       "escape": 0x1B, "backspace": 0x08, "delete": 0x2E, "del": 0x2E,
       "space": 0x20, "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
       "home": 0x24, "end": 0x23, "pageup": 0x21, "pagedown": 0x22,
       "ctrl": 0x11, "control": 0x11, "alt": 0x12, "shift": 0x10,
       "win": 0x5B, "insert": 0x2D, "capslock": 0x14}
for _i in range(1, 13):
    _VK["f%d" % _i] = 0x70 + _i - 1
for _c in "abcdefghijklmnopqrstuvwxyz0123456789":
    _VK[_c] = ord(_c.upper())

def desktop_key(spec):
    """spec like 'enter', 'alt+tab', 'ctrl+l', 'win+r'."""
    u = _user32()
    parts = [p.strip().lower()
             for p in str(spec).replace(" ", "").split("+") if p.strip()]
    vks = []
    for p in parts:
        if p not in _VK:
            raise PilotUnsupported("Unknown key: " + p)
        vks.append(_VK[p])
    if not vks:
        raise PilotUnsupported("Empty key spec.")
    for vk in vks:
        u.keybd_event(vk, 0, 0, 0)
    time.sleep(0.03)
    for vk in reversed(vks):
        u.keybd_event(vk, 0, 0x0002, 0)

def desktop_esc_pressed():
    if not _is_windows():
        return False
    try:
        return bool(ctypes.windll.user32.GetAsyncKeyState(0x1B) & 0x8000)
    except Exception:
        return False

# --------------------------------------------------- Pilot PC: the engine
PILOT_ACTIONS = ("click", "double_click", "type", "key", "scroll", "wait",
                 "ask_user", "done")

PILOT_PROMPT_HEAD = (
    "You are Pilot PC, the computer-control mode of the VISION assistant. "
    "You operate a Windows desktop: you see a screenshot and choose ONE "
    "action at a time.\n"
    "Reply with ONLY a single JSON object, no other text. Actions:\n"
    "{\"action\":\"click\",\"x\":123,\"y\":456,\"reason\":\"short reason\"}\n"
    "{\"action\":\"double_click\",\"x\":123,\"y\":456}\n"
    "{\"action\":\"type\",\"text\":\"...\"}\n"
    "{\"action\":\"key\",\"keys\":\"enter\"} - examples: enter, tab, esc, "
    "backspace, delete, alt+tab, ctrl+l, ctrl+c, ctrl+v, win+r\n"
    "{\"action\":\"scroll\",\"amount\":-3} - positive scrolls down, "
    "negative up, in wheel notches\n"
    "{\"action\":\"wait\",\"seconds\":2}\n"
    "{\"action\":\"ask_user\",\"question\":\"...\"}\n"
    "{\"action\":\"done\",\"summary\":\"...\"}\n"
    "Coordinates are pixels of the attached screenshot. Always include a "
    "short \"reason\". Set \"sensitive\": true when the action sends or "
    "submits anything, deletes or removes anything, pays, orders, "
    "publishes or shares. When the task is complete, answer done. When "
    "you are stuck or need information only the user has, use ask_user.")

_SENSITIVE_WORDS = ("send", "submit", "delete", "remove", "erase", "buy",
                    "purchase", "pay", "checkout", "place order", "publish",
                    "odosla", "odoslat", "odosli", "zmaz", "vymaz", "odstran",
                    "odstranit", "kupit", "zaplat", "zaplatit", "objedna",
                    "objednat", "publikuj", "zdielaj", "share")

def action_is_sensitive(a):
    if a.get("sensitive"):
        return True
    hay = " ".join(str(a.get(k, "")) for k in
                   ("text", "reason", "question", "summary")).lower()
    return any(w in hay for w in _SENSITIVE_WORDS)

def parse_action(text):
    """Extract the first JSON object with an 'action' key from model text."""
    if not text:
        return None
    t = text.strip()
    decoder = json.JSONDecoder()
    for candidate in [t] + [p.strip() for p in t.split("```")]:
        c = candidate[4:].strip() if candidate.startswith("json") else candidate
        start = c.find("{")
        while start >= 0:
            try:
                obj, _ = decoder.raw_decode(c[start:])
                if isinstance(obj, dict) and "action" in obj:
                    return obj
            except Exception:
                pass
            start = c.find("{", start + 1)
    return None

def describe_action(a):
    act = a.get("action", "?")
    if act in ("click", "double_click"):
        s = "%s (%s, %s)" % (act, a.get("x"), a.get("y"))
    elif act == "type":
        s = "type \"%s\"" % str(a.get("text", ""))[:80]
    elif act == "key":
        s = "key %s" % a.get("keys", "")
    elif act == "scroll":
        s = "scroll %s" % a.get("amount", "")
    elif act == "wait":
        s = "wait %ss" % a.get("seconds", "")
    elif act == "ask_user":
        s = "ask_user: %s" % str(a.get("question", ""))[:120]
    elif act == "done":
        s = "done: %s" % str(a.get("summary", ""))[:160]
    else:
        s = act
    reason = str(a.get("reason", "")).strip()
    return s + (" — " + reason if reason else "")

PILOT = {"status": "idle", "task": "", "step": 0, "max_steps": 25,
         "dry_run": False, "provider": None, "model": None,
         "confirm_sensitive": True, "pending": None, "message": "",
         "steps": [], "started": None, "speed": "balanced"}
PILOT_RT = {"stop": False, "decision": None, "resume": False,
            "thread": None, "instruct": None}
SPEED_PAUSES = {"deliberate": 1.5, "balanced": 0.5, "fast": 0.1}
_pilot_lock = threading.Lock()

def _pilot_set(**kw):
    with _pilot_lock:
        PILOT.update(kw)

def _pilot_log(entry):
    with _pilot_lock:
        entry = dict(entry)
        entry["n"] = len(PILOT["steps"]) + 1
        entry["ts"] = int(time.time())
        PILOT["steps"].append(entry)
    return entry

def _pilot_wait_decision(timeout=180):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if PILOT_RT["stop"]:
            return {"decision": "stop"}
        d = PILOT_RT["decision"]
        if d:
            PILOT_RT["decision"] = None
            return d
        time.sleep(0.25)
    return {"decision": "timeout"}

def _pilot_wait_resume(timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if PILOT_RT["stop"]:
            return False
        if PILOT_RT["resume"]:
            PILOT_RT["resume"] = False
            return True
        time.sleep(0.25)
    return False

def _fake_pilot_reply(step, task):
    """Deterministic model stand-in for the built-in self-test
    (POST /api/pilot/start with simulate=true). If the task contains
    'sensitivetest', the first action is a sensitive one, so the
    confirmation gate can be tested without a real provider."""
    if "sensitivetest" in task.lower().replace(" ", "").replace("-", ""):
        seq = [
            {"action": "type", "text": "odoslat testovaciu spravu",
             "sensitive": True, "reason": "simulated sensitive action"},
            {"action": "done", "summary": "Simulated sensitive task finished."},
        ]
    else:
        seq = [
            {"action": "click", "x": 640, "y": 360,
             "reason": "simulated click in the centre"},
            {"action": "type", "text": "hello from Pilot test",
             "reason": "simulated typing"},
            {"action": "key", "keys": "enter", "reason": "simulated Enter"},
            {"action": "done", "summary": "Simulated task finished."},
        ]
    return json.dumps(seq[min(step, len(seq) - 1)])

def _pilot_execute(a, dims):
    """Run one action on the real desktop. dims = (shot_w, shot_h, real_w,
    real_h); model coordinates are in shot pixels. Returns the new expected
    cursor position for click-like actions, else None."""
    shot_w, shot_h, real_w, real_h = dims
    act = a["action"]

    def mx(x):
        return int(float(x) * real_w / max(1, shot_w))

    def my(y):
        return int(float(y) * real_h / max(1, shot_h))

    if act == "click":
        desktop_click(mx(a.get("x", 0)), my(a.get("y", 0)))
        return mx(a.get("x", 0)), my(a.get("y", 0))
    if act == "double_click":
        desktop_click(mx(a.get("x", 0)), my(a.get("y", 0)), double=True)
        return mx(a.get("x", 0)), my(a.get("y", 0))
    if act == "type":
        desktop_type(a.get("text", ""))
        return None
    if act == "key":
        desktop_key(a.get("keys", ""))
        return None
    if act == "scroll":
        desktop_scroll(a.get("amount", 0))
        return None
    raise PilotUnsupported("Action cannot be executed: " + act)

def _pilot_loop(simulate):
    try:
        _pilot_run(simulate)
    except Exception as e:
        _pilot_log({"kind": "error", "text": "Pilot crashed: %s" % e})
        _pilot_set(status="error", message=str(e), pending=None)

def _pilot_run(simulate):
    task = PILOT["task"]
    max_steps = PILOT["max_steps"]
    dry = PILOT["dry_run"]
    expected_cursor = None
    try:
        expected_cursor = desktop_cursor()
    except Exception:
        expected_cursor = None
    invalid_streak = 0
    step = 0
    while step < max_steps:
        if PILOT_RT["stop"]:
            _pilot_log({"kind": "info", "text": "Stopped by user (STOP)."})
            _pilot_set(status="stopped", pending=None)
            return
        if PILOT_RT.get("instruct"):
            # Mid-task instruction change: the user replaced the task
            # while Pilot is running; the model sees the new task (and
            # the step history) from the next screenshot on.
            task = PILOT_RT["instruct"]
            PILOT_RT["instruct"] = None
            _pilot_set(task=task)
            _pilot_log({"kind": "info",
                        "text": "Task changed by user: " + task,
                        "summary": "Task changed: " + task[:120]})
        if not dry and not simulate and desktop_esc_pressed():
            _pilot_log({"kind": "info", "text": "Stopped with the Escape key."})
            _pilot_set(status="stopped", pending=None)
            return
        # user takeover detection: the mouse is somewhere Pilot did not
        # put it (or sits in the top-left failsafe corner) -> pause/stop
        if not dry and not simulate and expected_cursor is not None:
            try:
                cx, cy = desktop_cursor()
                if (cx, cy) == (0, 0):
                    _pilot_log({"kind": "info",
                                "text": "Failsafe: mouse moved to the "
                                        "top-left corner - task stopped."})
                    _pilot_set(status="stopped", pending=None)
                    return
                if step > 0 and (abs(cx - expected_cursor[0]) > 6
                                 or abs(cy - expected_cursor[1]) > 6):
                    _pilot_set(status="paused_user", pending=None)
                    _pilot_log({"kind": "info",
                                "text": "You moved the mouse - Pilot "
                                        "paused. Press Resume to continue."})
                    if not _pilot_wait_resume():
                        _pilot_set(status="stopped", pending=None)
                        return
                    _pilot_set(status="running")
                    try:
                        expected_cursor = desktop_cursor()
                    except Exception:
                        pass
            except PilotUnsupported:
                expected_cursor = None
        # screenshot
        img_b64 = None
        dims = (1280, 720, 1280, 720)
        try:
            png, sw, sh, rw, rh = desktop_screenshot_png()
            img_b64 = base64.b64encode(png).decode("ascii")
            dims = (sw, sh, rw, rh)
        except Exception as e:
            if dry or simulate:
                if step == 0:
                    _pilot_log({"kind": "info",
                                "text": "No screenshot available (%s) - "
                                        "planning only." % e})
            else:
                _pilot_log({"kind": "error",
                            "text": "Screenshot failed: %s" % e})
                _pilot_set(status="error", message=str(e), pending=None)
                return
        # ask the model
        hist = "\n".join(
            "- step %d: %s" % (s["n"], s.get("summary") or s.get("text", ""))
            for s in PILOT["steps"][-12:])
        prompt = (PILOT_PROMPT_HEAD
                  + "\n\nTask: " + task
                  + "\nScreen: %d x %d px (the attached screenshot)."
                  % (dims[0], dims[1])
                  + "\nSteps so far:\n" + (hist or "(none yet)"))
        if simulate:
            raw = _fake_pilot_reply(step, task)
            _pilot_set(provider="simulated", model="fake")
        else:
            res = route_vision(load_config(), prompt, img_b64,
                               PILOT["provider"])
            if "error" in res:
                tried = "; ".join("%s: %s" % (x["provider"], x.get("error", ""))
                                  for x in res["tried"])
                _pilot_log({"kind": "error",
                            "text": "No vision provider answered. " + tried})
                _pilot_set(status="error",
                           message="No vision provider answered.",
                           pending=None)
                return
            raw = res["reply"]
            _pilot_set(provider=res["provider"], model=res["model"])
        a = parse_action(raw)
        if not a or a.get("action") not in PILOT_ACTIONS:
            invalid_streak += 1
            _pilot_log({"kind": "error",
                        "text": "Model did not return a valid JSON action: %s"
                                % (raw or "")[:200]})
            if invalid_streak >= 3:
                _pilot_set(status="error", pending=None,
                           message="Model kept returning invalid actions.")
                return
            step += 1
            continue
        invalid_streak = 0
        act = a["action"]
        if act == "done":
            _pilot_log({"kind": "action", "action": "done",
                        "summary": describe_action(a)})
            _pilot_set(status="done", pending=None,
                       message=str(a.get("summary", "")))
            return
        if act == "ask_user":
            question = str(a.get("question", ""))
            _pilot_set(status="paused_confirm",
                       pending={"kind": "ask", "question": question,
                                "action": a})
            _pilot_log({"kind": "ask", "text": question,
                        "summary": "ask_user: " + question[:120]})
            d = _pilot_wait_decision()
            _pilot_set(pending=None)
            if d.get("decision") == "answer":
                ans = str(d.get("text", ""))[:300]
                _pilot_log({"kind": "info", "text": "User answered: " + ans,
                            "summary": "User answer: " + ans})
                _pilot_set(status="running")
            elif d.get("decision") == "skip":
                _pilot_log({"kind": "info", "text": "Question skipped by user.",
                            "summary": "User skipped the question."})
                _pilot_set(status="running")
            else:
                _pilot_log({"kind": "info",
                            "text": "No answer - task stopped."})
                _pilot_set(status="stopped")
                return
            step += 1
            _pilot_set(step=step)
            continue
        # sensitive-action gate (Skydive pauses the same way)
        if (not dry and PILOT.get("confirm_sensitive", True)
                and action_is_sensitive(a)):
            _pilot_set(status="paused_confirm",
                       pending={"kind": "sensitive", "action": a,
                                "summary": describe_action(a)})
            _pilot_log({"kind": "confirm",
                        "text": "Sensitive action needs your confirmation: "
                                + describe_action(a)})
            d = _pilot_wait_decision()
            _pilot_set(pending=None)
            if d.get("decision") != "approve":
                _pilot_log({"kind": "info",
                            "text": "Sensitive action skipped.",
                            "summary": "Sensitive action skipped by user."})
                if d.get("decision") == "stop":
                    _pilot_set(status="stopped")
                    return
                _pilot_set(status="running")
                step += 1
                _pilot_set(step=step)
                continue
            _pilot_set(status="running")
        if act == "wait":
            _pilot_log({"kind": "action", "action": "wait",
                        "summary": describe_action(a), "dry": dry})
            if not dry:
                secs = min(30.0, max(0.5, float(a.get("seconds", 2) or 2)))
                t0 = time.time()
                while time.time() - t0 < secs and not PILOT_RT["stop"]:
                    time.sleep(0.2)
            step += 1
            _pilot_set(step=step)
            continue
        if dry:
            _pilot_log({"kind": "action", "action": act, "dry": True,
                        "summary": "[dry-run] " + describe_action(a)})
        else:
            try:
                new_cursor = _pilot_execute(a, dims)
                if new_cursor:
                    expected_cursor = new_cursor
                else:
                    try:
                        expected_cursor = desktop_cursor()
                    except Exception:
                        pass
                _pilot_log({"kind": "action", "action": act,
                            "summary": describe_action(a), "dry": False})
            except Exception as e:
                _pilot_log({"kind": "error",
                            "text": "Action failed: %s" % e})
                _pilot_set(status="error", message=str(e), pending=None)
                return
        step += 1
        _pilot_set(step=step)
        time.sleep(SPEED_PAUSES.get(PILOT.get("speed", "balanced"), 0.5))
    _pilot_log({"kind": "info",
                "text": "Step limit (%d) reached." % max_steps})
    _pilot_set(status="done", pending=None, message="Step limit reached.")

# -------------------------------------------------------------------- server
class Handler(SimpleHTTPRequestHandler):
    server_version = "VISION-PC/" + VERSION

    def log_message(self, fmt, *args):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n <= 0:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except Exception:
            return {}

    # ------------------------------------------------------------ GET
    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/state":
            return self._api_state()
        if path == "/api/memory":
            return self._json(load_memory())
        if path == "/api/pilot/status":
            with _pilot_lock:
                return self._json(dict(PILOT))
        if path == "/api/agent/status":
            with _agent_lock:
                return self._json(dict(AGENT))
        if path == "/api/tools/search":
            qs = parse_qs(urlparse(self.path).query)
            q = (qs.get("q") or [""])[0]
            try:
                return self._json({"results": web_search(q, 8)})
            except Exception as e:
                return self._json({"error": str(e)}, 502)
        if path == "/api/tools/read":
            qs = parse_qs(urlparse(self.path).query)
            u = (qs.get("url") or [""])[0]
            try:
                return self._json({"url": u, "text": read_page(u)})
            except Exception as e:
                return self._json({"error": str(e)}, 502)
        if path == "/api/models":
            qs = parse_qs(urlparse(self.path).query)
            pid = (qs.get("provider") or [""])[0]
            if pid not in PROVIDERS:
                return self._json({"error": "unknown provider"}, 400)
            models, err = list_models(load_config(), pid)
            if models is None:
                return self._json({"error": err}, 502)
            return self._json({"provider": pid, "models": models})
        if path in ("/", "/index.html"):
            self.path = "/index.html"
        return SimpleHTTPRequestHandler.do_GET(self)

    def _api_state(self):
        cfg = load_config()
        provs = []
        for pid in AUTO_ORDER:
            p = PROVIDERS[pid]
            provs.append({
                "id": pid, "name": p["name"], "tier": p["tier"],
                "has_key": bool(cfg["keys"].get(pid)),
                "key_hint": ("..." + cfg["keys"][pid][-4:]) if cfg["keys"].get(pid) else "",
                "enabled": provider_enabled(cfg, pid),
                "model": provider_model(cfg, pid),
                "models": p["models"],
                "account": cfg["accounts"].get(pid, ""),
                "guide_en": p["guide_en"], "guide_sk": p["guide_sk"],
                "needs_account": pid == "cloudflare",
                "needs_base": pid == "custom",
            })
        conns = []
        for c in CONNECTIONS:
            saved = _conn_cfg(cfg, c["id"])
            conns.append({
                "id": c["id"], "name": c["name"],
                "fields": [{"key": k, "label": lbl,
                            "set": bool(saved.get(k))}
                           for k, lbl in c["fields"]],
                "guide_en": c["guide_en"], "guide_sk": c["guide_sk"],
                "configured": any(saved.get(k) for k, _ in c["fields"]),
            })
        self._json({
            "version": VERSION,
            "settings": cfg["settings"],
            "connections": conns,
            "custom_base": cfg.get("custom_base", ""),
            "providers": provs,
            "memory_count": len(load_memory()["facts"]),
            "system": {"os": platform.system() + " " + platform.release(),
                       "python": sys.version.split()[0],
                       "host": socket.gethostname(),
                       "pilot_control": _is_windows()},
        })

    # ------------------------------------------------------------ POST
    def do_POST(self):
        path = urlparse(self.path).path
        data = self._body()
        cfg = load_config()

        if path == "/api/agent/start":
            if AGENT["status"] in ("running", "paused_confirm"):
                return self._json({"error": "agent already running"}, 409)
            task = (data.get("task") or "").strip()
            if not task:
                return self._json({"error": "empty task"}, 400)
            AGENT_RT.update({"stop": False, "decision": None})
            _agent_set(status="running", task=task, step=0,
                       max_steps=max(1, min(30, int(
                           data.get("max_steps") or 12))),
                       answer="", steps=[], pending=None,
                       provider=None, model=None,
                       started=int(time.time()))
            th = threading.Thread(target=_agent_run,
                                  args=(bool(data.get("simulate")),),
                                  daemon=True)
            AGENT_RT["thread"] = th
            th.start()
            return self._json({"ok": True})

        if path == "/api/agent/stop":
            AGENT_RT["stop"] = True
            return self._json({"ok": True})

        if path == "/api/agent/confirm":
            AGENT_RT["decision"] = {
                "decision": data.get("decision") or "skip"}
            return self._json({"ok": True})

        if path == "/api/conn/set":
            cid = data.get("id")
            if cid not in [c["id"] for c in CONNECTIONS]:
                return self._json({"error": "unknown connection"}, 400)
            cur = dict(_conn_cfg(cfg, cid))
            for k, v in (data.get("fields") or {}).items():
                if isinstance(v, str):
                    if v.strip():
                        cur[k] = v.strip()
                    else:
                        cur.pop(k, None)
            cfg.setdefault("connections", {})[cid] = cur
            save_config(cfg)
            return self._json({"ok": True})

        if path == "/api/conn/test":
            cid = data.get("id")
            if cid not in [c["id"] for c in CONNECTIONS]:
                return self._json({"error": "unknown connection"}, 400)
            return self._json(conn_test(cfg, cid))

        if path == "/api/shutdown":
            # Background mode is stopped from the Stop launcher / UI.
            # The server only listens on 127.0.0.1, so this stays local.
            self._json({"ok": True, "bye": True})
            threading.Thread(target=_shutdown_server, daemon=True).start()
            return

        if path == "/api/chat":
            res = route_chat(cfg, data.get("history") or [], data.get("text", ""),
                             data.get("mode", "auto"), data.get("provider"),
                             data.get("model"))
            return self._json(res, 200 if "reply" in res else 502)

        if path == "/api/settings":
            for k in DEFAULT_SETTINGS:
                if k in data:
                    cfg["settings"][k] = data[k]
            save_config(cfg)
            return self._json({"ok": True, "settings": cfg["settings"]})

        if path == "/api/key":
            pid = data.get("provider")
            if pid not in PROVIDERS:
                return self._json({"error": "unknown provider"}, 400)
            key = (data.get("key") or "").strip()
            if key:
                cfg["keys"][pid] = key
            else:
                cfg["keys"].pop(pid, None)
            if "account" in data:
                cfg["accounts"][pid] = (data.get("account") or "").strip()
            if pid == "custom" and "base" in data:
                cfg["custom_base"] = (data.get("base") or "").strip()
            save_config(cfg)
            return self._json({"ok": True})

        if path == "/api/provider":
            pid = data.get("provider")
            if pid not in PROVIDERS:
                return self._json({"error": "unknown provider"}, 400)
            if "enabled" in data:
                cfg["enabled"][pid] = bool(data["enabled"])
            if "model" in data and data["model"]:
                cfg["models"][pid] = data["model"]
            save_config(cfg)
            return self._json({"ok": True})

        if path == "/api/test":
            pid = data.get("provider")
            if pid not in PROVIDERS:
                return self._json({"error": "unknown provider"}, 400)
            if not cfg["keys"].get(pid):
                return self._json({"ok": False, "error": "no key"})
            msgs = [{"role": "user", "content": "Reply with exactly: OK"}]
            reply, err = call_provider(cfg, pid, msgs)
            if reply:
                return self._json({"ok": True, "reply": reply[:80],
                                   "model": provider_model(cfg, pid)})
            return self._json({"ok": False, "error": err or "empty reply"})

        if path == "/api/memory":
            mem = load_memory()
            text = (data.get("text") or "").strip()
            if not text:
                return self._json({"error": "empty fact"}, 400)
            fact = {"id": uuid.uuid4().hex[:12], "text": text,
                    "ts": int(time.time())}
            mem["facts"].append(fact)
            save_memory(mem)
            return self._json({"ok": True, "fact": fact})

        if path == "/api/weather":
            return self._weather(data)

        if path == "/api/pilot/start":
            if PILOT["status"] in ("running", "paused_confirm", "paused_user"):
                return self._json({"error": "pilot already running"}, 409)
            task = (data.get("task") or "").strip()
            if not task:
                return self._json({"error": "empty task"}, 400)
            try:
                max_steps = max(1, min(200, int(data.get("max_steps") or 25)))
            except Exception:
                max_steps = 25
            PILOT_RT.update({"stop": False, "decision": None,
                             "resume": False, "instruct": None})
            speed = data.get("speed") or "balanced"
            if speed not in SPEED_PAUSES:
                speed = "balanced"
            _pilot_set(status="running", task=task, step=0,
                       max_steps=max_steps,
                       dry_run=bool(data.get("dry_run")),
                       provider=data.get("provider") or None,
                       model=None, speed=speed,
                       confirm_sensitive=bool(
                           data.get("confirm_sensitive", True)),
                       pending=None, message="", steps=[],
                       started=int(time.time()))
            th = threading.Thread(target=_pilot_loop,
                                  args=(bool(data.get("simulate")),),
                                  daemon=True)
            PILOT_RT["thread"] = th
            th.start()
            return self._json({"ok": True})

        if path == "/api/pilot/stop":
            PILOT_RT["stop"] = True
            return self._json({"ok": True})

        if path == "/api/pilot/instruct":
            text = (data.get("text") or "").strip()
            if PILOT["status"] not in ("running", "paused_confirm",
                                       "paused_user"):
                return self._json({"error": "pilot not running"}, 409)
            if not text:
                return self._json({"error": "empty instruction"}, 400)
            PILOT_RT["instruct"] = text
            return self._json({"ok": True})

        if path == "/api/pilot/resume":
            PILOT_RT["resume"] = True
            return self._json({"ok": True})

        if path == "/api/pilot/confirm":
            PILOT_RT["decision"] = {
                "decision": data.get("decision") or "skip",
                "text": data.get("text") or ""}
            return self._json({"ok": True})

        return self._json({"error": "not found"}, 404)

    def do_PUT(self):
        path = urlparse(self.path).path
        if path == "/api/memory":
            data = self._body()
            mem = load_memory()
            for f in mem["facts"]:
                if f["id"] == data.get("id"):
                    f["text"] = (data.get("text") or "").strip()
                    save_memory(mem)
                    return self._json({"ok": True})
            return self._json({"error": "not found"}, 404)
        return self._json({"error": "not found"}, 404)

    def do_DELETE(self):
        path = urlparse(self.path).path
        if path == "/api/memory":
            qs = parse_qs(urlparse(self.path).query)
            fid = (qs.get("id") or [""])[0]
            mem = load_memory()
            if fid == "ALL":
                mem["facts"] = []
            else:
                mem["facts"] = [f for f in mem["facts"] if f["id"] != fid]
            save_memory(mem)
            return self._json({"ok": True})
        if path == "/api/data":
            save_memory({"facts": []})
            cfg = load_config()
            cfg["keys"] = {}
            save_config(cfg)
            return self._json({"ok": True})
        return self._json({"error": "not found"}, 404)

    # ------------------------------------------------------------ weather
    def _weather(self, data):
        city = (data.get("city") or "").strip()
        if not city:
            return self._json({"error": "empty city"}, 400)
        q = urllib.parse.urlencode({"name": city, "count": 1,
                                    "language": "en", "format": "json"})
        status, body = http_json("https://geocoding-api.open-meteo.com/v1/search?" + q,
                                 method="GET", timeout=20)
        try:
            r = body["results"][0]
        except Exception:
            return self._json({"error": "city not found"}, 404)
        q2 = urllib.parse.urlencode({
            "latitude": r["latitude"], "longitude": r["longitude"],
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,weather_code,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "forecast_days": 5, "timezone": "auto"})
        status, w = http_json("https://api.open-meteo.com/v1/forecast?" + q2,
                              method="GET", timeout=20)
        if status != 200:
            return self._json({"error": err_text(status, w)}, 502)
        return self._json({"place": r.get("name"), "country": r.get("country"),
                           "current": w.get("current"), "daily": w.get("daily")})

_SERVER = None


def _shutdown_server():
    time.sleep(0.3)
    if _SERVER is not None:
        _SERVER.shutdown()


def _already_running():
    try:
        s = socket.create_connection(("127.0.0.1", PORT), timeout=1)
        s.close()
        return True
    except Exception:
        return False


def _open_program_window(url):
    """Open VISION as its OWN program window (Edge/Chrome --app mode =
    own window and taskbar icon, no browser tabs), falling back to the
    default browser. Stdlib only, nothing installed."""
    if sys.platform.startswith("win"):
        import shutil, subprocess
        cands = []
        for env in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"):
            root = os.environ.get(env, "")
            if root:
                cands += [os.path.join(root, "Microsoft", "Edge",
                                       "Application", "msedge.exe"),
                          os.path.join(root, "Google", "Chrome",
                                       "Application", "chrome.exe")]
        for exe in cands + [shutil.which("msedge"), shutil.which("chrome")]:
            if exe and os.path.exists(exe):
                try:
                    subprocess.Popen([exe, "--app=" + url,
                                      "--window-size=1180,820"])
                    return
                except Exception:
                    pass
    webbrowser.open(url)


def main():
    global _SERVER
    os.chdir(WEB)
    url = "http://127.0.0.1:%d/" % PORT
    background = "--background" in sys.argv
    if _already_running():
        # Second start = just show the program window, never a second server.
        print("VISION PC already runs in the background at %s" % url)
        if "--no-open" not in sys.argv:
            _open_program_window(url)
        return
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    _SERVER = srv
    try:
        with open(PIDFILE, "w") as f:
            f.write(str(os.getpid()))
    except Exception:
        pass
    print("VISION PC %s running at %s (Ctrl+C to stop)%s"
          % (VERSION, url, " [background]" if background else ""))
    if "--no-open" not in sys.argv:
        threading.Timer(0.6, lambda: _open_program_window(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nVISION PC stopped.")
    finally:
        try:
            os.remove(PIDFILE)
        except Exception:
            pass

if __name__ == "__main__":
    main()
