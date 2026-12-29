"""The GitHub key of the node (a personal access token, optional for the public r00t-man/Kaskad-K-3-PRO mirror): the public
mirror gives the AmneziaWG core, the site-template catalog and the updates of gokaskad without a key; private
repositories still need it.

One order of lookup for everybody (install.sh ``kaskad_gh_token``, ``kaskad.gw.inbounds.awg.gh_token``):

    bot          /etc/kaskad/bot_state/system   UPDATE_TOKEN=<key>     menu 8 → 6, the updater, the panel
    config       /etc/kaskad/config             GITHUB_PAT="<key>"     written together with the line above
    env          GH_TOKEN / GITHUB_TOKEN of the environment             how the loaders of the go series pass it
    goinstaller  /opt/go-installer/token (the first line)               goInstaller's own key — not ours to change

``save()`` writes «bot» and «config» the way the menu does when a key worked (``bot_set_state "system"
"UPDATE_TOKEN=…"`` and ``save_config_val GITHUB_PAT …``): the bot's file keeps its other lines, /etc/kaskad/config
keeps every other line and is written atomically, 0600 (bash ``source``s it — a key is only ``[A-Za-z0-9_]``, so
nothing in it can run). ``delete()`` clears both; a key of the environment or of goInstaller stays in use, and
``status()`` says where the key in use comes from.

``check(key)`` asks GitHub for the first byte of ``bin/awg-linux-amd64`` of main, then of test — the request
``fetch_core`` makes, so «работает» means «the core downloads». The result for the key in use is kept in
/etc/kaskad/panel/github.json (0600): ``{"fp": the first 16 hex of its SHA-256, "ok", "reason", "error", "at"}`` —
never the key itself. The key goes nowhere else: not to the log, not to an answer, not to argv (only to the
``Authorization`` header of the request to GitHub).
"""

import hashlib
import json
import os
import re
import shlex
import socket
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

from . import paths, util
from .i18n import tr

KEY_RE = re.compile(r"(?:ghp_|github_pat_)[A-Za-z0-9_]{20,240}")           # whole string (fullmatch): no "\n" at the end
PUBLIC_REPO = "r00t-man/Kaskad-K-3-PRO"                              # the public mirror of the product and its cores


def is_public(repo=None):
    """True for the public r00t-man/Kaskad-K-3-PRO mirror: its files are read without a GitHub key."""
    return (REPO if repo is None else repo) == PUBLIC_REPO


def mirror_catalog_path(repo=None):
    """The site-template catalog inside the repository: a product checkout keeps it in assets/, the public
    bundle under offline-bundle/kaskad-pro-dev/assets/."""
    return ("offline-bundle/kaskad-pro-dev/assets/templates_catalog.json.gz" if is_public(repo)
            else "assets/templates_catalog.json.gz")


REPO = os.environ.get("AWG_REPO") or PUBLIC_REPO   # the public r00t-man/Kaskad-K-3-PRO mirror of the core (awg.CORE_REPO)
REFS = ("main", "test")                                     # its branches, in the order fetch_core tries them
CORE_PATH = os.environ.get("AWG_CORE_PATH") or (
    "offline-bundle/kaskad-pro-dev/bin" if is_public(REPO) else "bin")
OURS = ("bot", "config")                 # the sources save() and delete() write
CHECK_TIMEOUT = 10                       # s per request; main, then test — at most two
CHECK_FILE = CORE_PATH + "/awg-linux-amd64"       # the smallest file of the core: what fetch_core downloads
BAD_FPS_MAX = 16                         # bounded history of rejected key fingerprints in github.json
_FP_RE = re.compile(r"\A[0-9a-f]{16}\Z")
_REPO_RE = re.compile(r"\A[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}/[A-Za-z0-9_][A-Za-z0-9_.-]{0,99}\Z")
SSH_TIERS = ("goinstaller", "gokaskad", "custom")
_SSH_PEM_MAX = 16384
_LAZY = {"BAD_FORMAT": "ghkey.bad_format"}   # BAD_FORMAT: panel.api and setup.steps import it


def __getattr__(name):
    """BAD_FORMAT in the language of the moment (PEP 562): a text of the module is not fixed at import."""
    if name in _LAZY:
        return tr(_LAZY[name])
    raise AttributeError("module %r has no attribute %r" % (__name__, name))


def bot_file():
    return os.path.join(paths.bot_state(), "system")


def status_path():
    return os.path.join(paths.panel_dir(), "github.json")


def valid(key):
    return isinstance(key, str) and bool(KEY_RE.fullmatch(key))


def _value(path, name):
    """``NAME=value`` / ``NAME="value"`` of a 2.x file — its first line of ``name`` (bash: ``grep … | head -1``;
    ``save_config_val`` leaves one); '' when there is none."""
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.startswith(name + "="):
                    v = line.split("=", 1)[1].strip()
                    if len(v) >= 2 and v[0] == v[-1] == '"':
                        v = v[1:-1]
                    return re.sub(r"\\(.)", r"\1", v).strip()
    except (OSError, UnicodeDecodeError):
        pass
    return ""


def _goinstaller():
    try:
        with open(os.environ.get("GOINST_TOKEN_FILE") or "/opt/go-installer/token", encoding="utf-8") as f:
            return "".join(f.readline().split())
    except (OSError, UnicodeDecodeError):
        return ""


def candidates():
    """Unique ``(key, source)`` pairs in the lookup order of install.sh ``kaskad_gh_token``:
    bot, config, env (GH_TOKEN, GITHUB_TOKEN), goinstaller."""
    raw = (
        ("bot", lambda: _value(bot_file(), "UPDATE_TOKEN")),
        ("config", lambda: _value(paths.config(), "GITHUB_PAT")),
        ("env", lambda: os.environ.get("GH_TOKEN") or ""),
        ("env", lambda: os.environ.get("GITHUB_TOKEN") or ""),
        ("goinstaller", _goinstaller),
    )
    out, seen = [], set()
    for src, get in raw:
        key = (get() or "").strip()
        if key and key not in seen:
            seen.add(key)
            out.append((key, src))
    return out


def current():
    """(key, source) in the order of install.sh ``kaskad_gh_token``; ('', None) when there is none.
    Skips a cached ``bot``/``config`` key whose fingerprint is recorded as ``bad`` in github.json when a
    different valid (KEY_RE) non-bad key exists in another source (e.g. env or /opt/go-installer/token)."""
    cands = candidates()
    if not cands:
        return "", None
    first_key, first_src = cands[0]
    if first_src not in OURS:
        return first_key, first_src
    bad = _bad_fps()
    if not bad or fingerprint(first_key) not in bad:
        return first_key, first_src
    for key, src in cands[1:]:
        if valid(key) and fingerprint(key) not in bad:
            return key, src
    return first_key, first_src


def ordered_candidates():
    """Unique ``(key, source)`` pairs starting with ``current()``, followed by remaining valid non-bad
    candidates in lookup order."""
    cands = candidates()
    if not cands:
        return []
    cur = current()
    bad = _bad_fps()
    out = [cur] if cur[0] else []
    seen = {cur[0]} if cur[0] else set()
    for key, src in cands:
        if key in seen:
            continue
        if valid(key) and fingerprint(key) not in bad:
            seen.add(key)
            out.append((key, src))
    return out


def fingerprint(key):
    return hashlib.sha256(key.encode("utf-8", "replace")).hexdigest()[:16]


def _last():
    raw = util.read_text(status_path())
    try:
        doc = json.loads(raw) if raw else {}
    except ValueError:
        doc = {}
    return doc if isinstance(doc, dict) else {}


def _bad_fps_list(doc=None):
    doc = _last() if doc is None else doc
    if not isinstance(doc, dict):
        return []
    out = []
    raw = doc.get("bad_fps")
    if isinstance(raw, list):
        for x in raw:
            if isinstance(x, str) and _FP_RE.match(x) and x not in out:
                out.append(x)
    fp = doc.get("fp")
    if doc.get("ok") is False and doc.get("reason") == "bad" and isinstance(fp, str) and _FP_RE.match(fp):
        if fp not in out:
            out.append(fp)
    return out[-BAD_FPS_MAX:]


def _bad_fps(doc=None):
    return set(_bad_fps_list(doc))


def _unmark_bad(key):
    """Clear ``key``'s fingerprint from ``bad_fps`` (and stale bad ``last``) on explicit ``save()``."""
    prev = _last()
    if not prev:
        return
    fp = fingerprint(key)
    bad = _bad_fps_list(prev)
    changed = False
    if fp in bad:
        bad = [x for x in bad if x != fp]
        changed = True
    if prev.get("fp") == fp and prev.get("ok") is False and prev.get("reason") == "bad":
        prev = dict(prev)
        prev["fp"] = ""
        prev["reason"] = ""
        changed = True
    if changed:
        prev = dict(prev, bad_fps=bad)
        util.ensure_dir(paths.panel_dir(), 0o700)
        util.atomic_write(status_path(), json.dumps(prev, ensure_ascii=False, sort_keys=True) + "\n", 0o600)


def remember(key, res):
    """Keep the result of a check of ``key`` (its fingerprint, never the key)."""
    fp = fingerprint(key)
    prev = _last()
    bad = [x for x in _bad_fps_list(prev) if x != fp]
    ok = bool(res.get("ok"))
    reason = str(res.get("reason") or "")
    if not ok and reason == "bad":
        bad.append(fp)
    bad = bad[-BAD_FPS_MAX:]
    doc = {"schema": 1, "fp": fp, "ok": ok, "reason": reason,
           "error": util.redact(str(res.get("error") or "")), "at": util.now_iso(), "bad_fps": bad}
    if isinstance(prev.get("ssh"), dict):
        doc["ssh"] = dict(prev["ssh"])
    util.ensure_dir(paths.panel_dir(), 0o700)
    util.atomic_write(status_path(), json.dumps(doc, ensure_ascii=False, sort_keys=True) + "\n", 0o600)


def status():
    """What the panel shows — never the key: ``{"set", "source": bot|config|env|goinstaller|None, "ours", "state":
    none|ok|bad|unchecked, "checked", "error", "repo"}``. ``unchecked`` — set, but not checked by the panel yet (a key
    of the menu, of goInstaller) or GitHub did not answer the last check (``error`` says so)."""
    key, src = current()
    last = _last()
    out = {"set": bool(key), "source": src, "ours": src in OURS, "state": "none", "checked": None, "error": "",
           "repo": REPO, "ssh": ssh_status(last)}
    if not key:
        return out
    out["state"] = "unchecked"
    fp = fingerprint(key)
    if last.get("fp") == fp:
        at = last.get("at") if isinstance(last.get("at"), str) else None
        if last.get("ok") is True:
            out["state"], out["checked"] = "ok", at
        else:
            # GitHub answered «no» — checked and bad; it did not answer — still unchecked (no time of a check)
            out["state"] = "bad" if last.get("reason") == "bad" else "unchecked"
            out["checked"] = at if out["state"] == "bad" else None
            out["error"] = str(last.get("error") or "")
    elif fp in _bad_fps(last):
        at = last.get("at") if isinstance(last.get("at"), str) else None
        out["state"] = "bad"
        out["checked"] = at
        out["error"] = str(last.get("error") or "") if last.get("reason") == "bad" else ""
    return out


def _ssh_tier_paths():
    pdir = paths.panel_dir()
    goinst_env = (os.environ.get("GOINST_SSH_KEY") or "").strip()
    goinst_list = [p for p in (goinst_env, "/opt/go-installer/deploy_key", "/opt/go-installer/id_ed25519",
                               "/root/.ssh/goinstaller_ed25519") if p]
    gokaskad_list = [os.path.join(pdir, "github_deploy_key"), "/etc/kaskad/ssh/deploy_key",
                     "/root/.ssh/gokaskad_ed25519"]
    custom_list = [os.path.join(pdir, "github_custom_deploy_key")]
    return {"goinstaller": goinst_list, "gokaskad": gokaskad_list, "custom": custom_list}


def valid_repo(repo):
    return isinstance(repo, str) and bool(_REPO_RE.fullmatch(repo.strip())) and ".." not in repo


def valid_ssh_key(pem):
    if not isinstance(pem, str):
        return False
    s = pem.strip()
    if not s or len(s) > _SSH_PEM_MAX or "\x00" in s:
        return False
    return (s.startswith("-----BEGIN ") and "PRIVATE KEY-----" in s[:64] and
            s.endswith("PRIVATE KEY-----"))


def _find_ssh_key(tier):
    for p in _ssh_tier_paths().get(tier, ()):
        try:
            st = os.stat(p)
            if st.st_size > 0 and st.st_size <= _SSH_PEM_MAX:
                raw = util.read_text(p) or ""
                if valid_ssh_key(raw):
                    fp = "SHA256:" + hashlib.sha256(raw.strip().encode("utf-8", "replace")).hexdigest()[:16]
                    return p, fp
        except OSError:
            continue
    return "", ""


def ssh_status(last=None):
    doc = _last() if last is None else last
    ssh_doc = doc.get("ssh") if isinstance(doc.get("ssh"), dict) else {}
    pref = ssh_doc.get("tier") if ssh_doc.get("tier") in SSH_TIERS + ("auto",) else "auto"
    custom_repo = ssh_doc.get("custom_repo") if valid_repo(ssh_doc.get("custom_repo") or "") else ""
    cands = []
    default_repos = {"goinstaller": "r00t-man/Kaskad-K-3-PRO", "gokaskad": REPO, "custom": custom_repo}
    found = {}
    for tier in SSH_TIERS:
        p, fp = _find_ssh_key(tier)
        found[tier] = (p, fp)
        cands.append({
            "id": tier,
            "present": bool(p),
            "fp": fp,
            "repo": default_repos[tier],
            "ours": tier in ("gokaskad", "custom") and p.startswith(paths.panel_dir()),
        })
    active = None
    if pref in SSH_TIERS and found[pref][0]:
        active = pref
    else:
        for tier in SSH_TIERS:
            if found[tier][0]:
                active = tier
                break
    state = "none"
    checked = None
    error = ""
    if active:
        state = "unchecked"
        cur_fp = found[active][1]
        if ssh_doc.get("checked_fp") == cur_fp and cur_fp:
            if ssh_doc.get("ok") is True:
                state = "ok"
                checked = ssh_doc.get("at") if isinstance(ssh_doc.get("at"), str) else None
            elif ssh_doc.get("reason") == "bad":
                state = "bad"
                checked = ssh_doc.get("at") if isinstance(ssh_doc.get("at"), str) else None
                error = str(ssh_doc.get("error") or "")
            else:
                error = str(ssh_doc.get("error") or "")
    return {
        "preferred_tier": pref,
        "active_tier": active,
        "custom_repo": custom_repo,
        "state": state,
        "checked": checked,
        "error": error,
        "candidates": cands,
    }


def select_ssh(tier="auto", custom_repo=None, private_key=None, key_tier=None):
    if tier not in SSH_TIERS + ("auto",):
        raise ValueError("invalid ssh tier")
    prev = dict(_last())
    ssh_doc = dict(prev.get("ssh")) if isinstance(prev.get("ssh"), dict) else {}
    if custom_repo is not None:
        cr = str(custom_repo).strip()
        if cr and not valid_repo(cr):
            raise ValueError("invalid repository slug")
        ssh_doc["custom_repo"] = cr
    if private_key is not None:
        pk = str(private_key).strip()
        target_tier = key_tier if key_tier in ("gokaskad", "custom") else (tier if tier in ("gokaskad", "custom") else "custom")
        dest = os.path.join(paths.panel_dir(), "github_deploy_key" if target_tier == "gokaskad" else "github_custom_deploy_key")
        if pk == "":
            if os.path.exists(dest):
                os.unlink(dest)
        else:
            if not valid_ssh_key(pk):
                raise ValueError("invalid OpenSSH private key")
            util.ensure_dir(paths.panel_dir(), 0o700)
            util.atomic_write(dest, pk + "\n", 0o600)
    ssh_doc["tier"] = tier
    prev["ssh"] = ssh_doc
    util.ensure_dir(paths.panel_dir(), 0o700)
    util.atomic_write(status_path(), json.dumps(prev, ensure_ascii=False, sort_keys=True) + "\n", 0o600)
    return ssh_status(prev)


def check_ssh(tier=None, repo=None, timeout=CHECK_TIMEOUT):
    st = ssh_status()
    order = [tier] if tier in SSH_TIERS else ([st["preferred_tier"]] if st["preferred_tier"] in SSH_TIERS else [])
    for t_id in SSH_TIERS:
        if t_id not in order:
            order.append(t_id)
    chosen_tier, key_path, key_fp = None, "", ""
    for t_id in order:
        p, fp = _find_ssh_key(t_id)
        if p:
            chosen_tier, key_path, key_fp = t_id, p, fp
            break
    if not key_path:
        return {"ok": False, "reason": "missing", "error": "SSH deploy key not found"}
    target_repo = (str(repo).strip() if repo else "") or (
        st["custom_repo"] if chosen_tier == "custom" and st["custom_repo"] else (
            "r00t-man/Kaskad-K-3-PRO" if chosen_tier == "goinstaller" else REPO
        )
    )
    if target_repo and not valid_repo(target_repo):
        return {"ok": False, "reason": "bad", "error": "Invalid repository slug"}
    ssh_cmd = (
        "ssh -i %s -o BatchMode=yes -o IdentitiesOnly=yes "
        "-o StrictHostKeyChecking=accept-new -o ConnectTimeout=5" % shlex.quote(key_path)
    )
    env = dict(os.environ, GIT_SSH_COMMAND=ssh_cmd, GIT_TERMINAL_PROMPT="0")
    try:
        proc = subprocess.run(
            ["git", "ls-remote", "--heads", "git@github.com:%s.git" % target_repo],
            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout, check=False
        )
        out_err = util.redact((proc.stderr or b"").decode("utf-8", "replace").strip())
        if proc.returncode == 0:
            res = {"ok": True, "tier": chosen_tier, "repo": target_repo}
        elif "Permission denied" in out_err or "Repository not found" in out_err or "ERROR:" in out_err:
            res = {"ok": False, "reason": "bad", "tier": chosen_tier, "repo": target_repo,
                   "error": out_err.splitlines()[-1][:200] if out_err else "GitHub rejected SSH deploy key"}
        else:
            res = {"ok": False, "reason": "net", "tier": chosen_tier, "repo": target_repo,
                   "error": out_err.splitlines()[-1][:200] if out_err else tr("ghkey.net")}
    except (OSError, subprocess.TimeoutExpired):
        res = {"ok": False, "reason": "net", "tier": chosen_tier, "repo": target_repo, "error": tr("ghkey.net")}
    prev = dict(_last())
    ssh_doc = dict(prev.get("ssh")) if isinstance(prev.get("ssh"), dict) else {}
    ssh_doc.update({
        "checked_fp": key_fp,
        "ok": bool(res.get("ok")),
        "reason": str(res.get("reason") or ""),
        "error": util.redact(str(res.get("error") or "")),
        "at": util.now_iso(),
    })
    prev["ssh"] = ssh_doc
    util.ensure_dir(paths.panel_dir(), 0o700)
    util.atomic_write(status_path(), json.dumps(prev, ensure_ascii=False, sort_keys=True) + "\n", 0o600)
    return res


_PORTS = {"https": 443, "http": 80}


def _origin(url):
    """(scheme, host, port) of a URL, the port of the scheme when none is written; None — no such thing (no host, a
    port that is no number, a user or password before «@» — ``https://evil.example@raw.githubusercontent.com`` is
    not an address the key may follow): it is the same as nothing, itself included."""
    try:
        u = urllib.parse.urlsplit(url)
        if "@" in u.netloc:                  # urlsplit takes everything before the last «@» as user:password
            return None
        scheme = (u.scheme or "").lower()
        port = u.port if u.port is not None else _PORTS.get(scheme)
    except ValueError:
        return None
    return (scheme, u.hostname, port) if scheme and u.hostname and port is not None else None


class _KeyStaysHome(urllib.request.HTTPRedirectHandler):
    """urllib carries every header of a request over a redirect, «Authorization» too: the key would go to whatever
    GitHub (or something in between) redirects to. It goes on only to the same scheme, host and port (``_origin``);
    anywhere else the request goes without it — another host, another port, another scheme of the same host. A
    redirect from https to anything but https is not followed at all (HTTPError with the code of the redirect, like
    a redirect urllib itself refuses): without the key the private repository answers 404, which reads as «a bad
    key», and what came back in clear could be anybody's."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old, to = _origin(req.full_url), _origin(newurl)
        if old is not None and old[0] == "https" and (to is None or to[0] != "https"):
            raise urllib.error.HTTPError(req.full_url, code, msg, headers, fp)
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None and (old is None or old != to):
            new.remove_header("Authorization")
        return new


_OPENER = urllib.request.build_opener(_KeyStaysHome())
CONNECT_EACH = 5                         # s one address may take when the addresses share a deadline (``connect_s``)


def _families(infos):
    """The addresses of ``getaddrinfo`` with the families taking turns (IPv6, IPv4, IPv6 …, the first family first,
    RFC 8305 §4): a node with a broken IPv6 route reaches the IPv4 address second, not after every IPv6 one."""
    if not infos:
        return []
    first = [a for a in infos if a[0] == infos[0][0]]
    other = [a for a in infos if a[0] != infos[0][0]]
    out = []
    for i in range(max(len(first), len(other))):
        out.extend(x[i] for x in (first, other) if i < len(x))
    return out


def _connect(address, timeout, source_address=None, by=0.0):
    """``socket.create_connection`` with one deadline ``by`` (``_clock()`` seconds) for every address of the host:
    each gets at most CONNECT_EACH s (the last one — whatever is left), none starts after ``by``. A black-holed GitHub
    with eight addresses no longer holds the caller eight times ``timeout``. The socket keeps ``timeout`` for reads."""
    host, port = address
    infos = _families(socket.getaddrinfo(host, port, 0, socket.SOCK_STREAM))
    per = timeout if isinstance(timeout, (int, float)) else socket.getdefaulttimeout()
    err = None
    for i, (af, kind, proto, _, sa) in enumerate(infos):
        left = by - _clock()
        if left <= 0:
            break
        wait = left if i == len(infos) - 1 else min(left, CONNECT_EACH)
        s = None
        try:
            s = socket.socket(af, kind, proto)
            s.settimeout(wait if per is None else min(wait, per))
            if source_address:
                s.bind(source_address)
            s.connect(sa)
            s.settimeout(per)
            return s
        except OSError as e:
            err = e
            if s is not None:
                s.close()
    raise err if err is not None else socket.timeout("connect to %s: no time left" % host)


def _clock():
    return time.monotonic()


class _ConnectBy(urllib.request.HTTPSHandler):
    """HTTPS whose connects (every address, the redirects of the same request too) share one deadline."""

    def __init__(self, by):
        urllib.request.HTTPSHandler.__init__(self)
        self.by = by

    def do_open(self, http_class, req, **kw):
        def conn(host, **a):
            c = http_class(host, **a)
            c._create_connection = lambda address, timeout, source=None: _connect(address, timeout, source, self.by)
            return c
        return urllib.request.HTTPSHandler.do_open(self, conn, req, **kw)


def open_github(req, timeout, connect_s=None):
    """A request with the key to GitHub (the check here, the core in ``awg.fetch_core``, the clips of
    ``panel.media``): redirects to another host, port or scheme go without the key, from https to plain http — are
    not followed (``_KeyStaysHome``). ``connect_s`` — all the connects of this request
    together take at most that many seconds (``_connect``); None — each address may take ``timeout`` as before."""
    if connect_s is None:
        return _OPENER.open(req, timeout=timeout)
    return urllib.request.build_opener(_KeyStaysHome(), _ConnectBy(_clock() + connect_s)).open(req, timeout=timeout)


def _check_one(key, timeout=CHECK_TIMEOUT):
    """Check a single explicit GitHub token against ``REPO``."""
    for ref in REFS:
        url = "https://raw.githubusercontent.com/%s/%s/%s" % (REPO, ref, CHECK_FILE)
        req = urllib.request.Request(url, headers={"Authorization": "token " + key, "User-Agent": "kaskad",
                                                   "Range": "bytes=0-0"})
        try:
            with open_github(req, timeout) as r:
                r.read(1)
            return {"ok": True, "ref": ref}
        except urllib.error.HTTPError as e:
            code = e.code
            e.close()
            if code == 404:
                continue
            if code in (401, 403):
                return {"ok": False, "reason": "bad",
                        "error": tr("ghkey.refused", code=code)}
            return {"ok": False, "reason": "net", "error": tr("ghkey.http", code=code)}
        except (urllib.error.URLError, OSError, ValueError):
            return {"ok": False, "reason": "net", "error": tr("ghkey.net")}
    return {"ok": False, "reason": "bad", "error": tr("ghkey.no_repo", repo=REPO)}


def check_candidates(timeout=CHECK_TIMEOUT):
    """Check ``ordered_candidates()`` in priority order, remembering rejected fingerprints on 401/403/404 and
    falling back to the next distinct valid candidate. Never returns or logs any token."""
    cands = ordered_candidates()
    if not cands:
        return {"ok": False, "reason": "bad", "error": tr("ghkey.no_repo", repo=REPO)}
    last_res = None
    for cand_key, cand_src in cands:
        res = _check_one(cand_key, timeout)
        last_res = res
        if res.get("ok"):
            remember(cand_key, res)
            return dict(res, source=cand_src)
        if res.get("reason") == "bad":
            remember(cand_key, res)
            continue
        return res
    return last_res or {"ok": False, "reason": "bad", "error": tr("ghkey.no_repo", repo=REPO)}


def check(key=None, timeout=CHECK_TIMEOUT):
    """Does GitHub give the AmneziaWG core with ``key``? -> ``{"ok": True, "ref"}`` or ``{"ok": False, "reason":
    "bad" | "net", "error": <localized text>}`` — «bad»: GitHub refused the key (401/403) or does not show the
    repository with it (404 on every branch); «net»: no answer (the key may be fine).
    When ``key`` is None, tries ``ordered_candidates()`` in order with 401/403/404 fallback (``check_candidates``)."""
    if key is None:
        return check_candidates(timeout=timeout)
    return _check_one(key, timeout=timeout)


def _write_bot(key):
    """``bot_set_state "system" "UPDATE_TOKEN=<key>"``, keeping the other lines of the file; ``key`` None — the line
    goes (and the file, when nothing else is in it)."""
    p = bot_file()
    lines = [ln for ln in (util.read_text(p) or "").splitlines() if ln.strip() and not ln.startswith("UPDATE_TOKEN=")]
    if key:
        lines.insert(0, "UPDATE_TOKEN=%s" % key)
    if lines:
        util.ensure_dir(paths.bot_state(), 0o700)
        util.atomic_write(p, "\n".join(lines) + "\n", 0o600)
    elif os.path.exists(p):
        os.unlink(p)


def save(key, res=None):
    """Write ``key`` where the menu writes a key that works (bot_state/system and GITHUB_PAT of /etc/kaskad/config);
    ``res`` — its check, kept for ``status()``. ValueError for anything but a GitHub key (it goes into a file bash
    sources)."""
    if not valid(key):
        raise ValueError("not a GitHub key")
    from .bot import config as bconf
    _write_bot(key)
    bconf.save_value("GITHUB_PAT", key)
    if res is not None:
        remember(key, res)
    else:
        _unmark_bad(key)


def delete():
    """Clear our key (bot_state/system and GITHUB_PAT); a key of the environment or of goInstaller stays in use.
    -> True when there was one of ours."""
    from .bot import config as bconf
    had_bot, had_conf = bool(_value(bot_file(), "UPDATE_TOKEN")), bool(_value(paths.config(), "GITHUB_PAT"))
    _write_bot(None)
    if had_conf:
        bconf.save_value("GITHUB_PAT", "")
    return had_bot or had_conf
