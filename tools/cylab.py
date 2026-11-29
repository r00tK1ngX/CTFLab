#!/usr/bin/env python3
"""
cylab.py — CLI cho nền tảng CyLab Security Academy (picoCTF đã chuyển sang đây).

Env (không hardcode credential vào file):
    PICO_USER   username
    PICO_PW     password
Session được cache ở ~/.cylab_session.json (chmod 600).

Ví dụ:
    python3 cylab.py whoami
    python3 cylab.py search horsetrack
    python3 cylab.py show 353
    python3 cylab.py instance 353            # GET trạng thái
    python3 cylab.py instance 353 --start    # PUT để dựng lại
    python3 cylab.py files 353               # tải attachment vào ./src
    python3 cylab.py submit 353 'academy{...}'
    python3 cylab.py events
"""
import argparse, json, os, pathlib, re, sys, urllib.request

BASE = "https://learn.cylabacademy.org"
JAR = pathlib.Path(os.path.expanduser("~/.cylab_session.json"))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")


def _requests():
    try:
        import requests
        return requests
    except ImportError:
        sys.exit("pip install requests")


def session(need_auth=True):
    requests = _requests()
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept": "application/json, text/plain, */*",
                      "Origin": BASE, "Referer": BASE + "/"})
    if JAR.exists():
        for k, v in json.loads(JAR.read_text()).items():
            if k == "csrftoken":          # sẽ được cấp lại mới, tránh cookie trùng tên
                continue
            s.cookies.set(k, v)
    s.get(BASE + "/", timeout=30)
    s.get(BASE + "/api/_allauth/browser/v1/config", timeout=30)   # <- nơi cấp csrftoken
    if need_auth:
        r = req(s, "GET", "/api/_allauth/browser/v1/auth/session")
        if not (r.ok and r.json().get("meta", {}).get("is_authenticated")):
            u, p = os.environ.get("PICO_USER"), os.environ.get("PICO_PW")
            if not (u and p):
                sys.exit("chưa đăng nhập và thiếu env PICO_USER/PICO_PW")
            r = req(s, "POST", "/api/_allauth/browser/v1/auth/login",
                    json={"username": u, "password": p})
            if not r.ok:
                sys.exit(f"login thất bại: {r.status_code} {r.text[:200]}")
            save(s)
    return s


def save(s):
    requests = _requests()
    JAR.write_text(json.dumps(requests.utils.dict_from_cookiejar(s.cookies), indent=2))
    JAR.chmod(0o600)


def csrf(s):
    for c in s.cookies:
        if c.name == "csrftoken":
            return c.value
    return ""


def req(s, method, path, **kw):
    h = {"X-CSRFToken": csrf(s)}
    h.update(kw.pop("headers", {}))
    return s.request(method, BASE + path, timeout=90, headers=h, **kw)


def jget(s, path, **kw):
    r = req(s, "GET", path, **kw)
    if not r.ok:
        sys.exit(f"GET {path} -> {r.status_code} {r.text[:300]}")
    return r.json()


# --------------------------------------------------------------------------- commands
def cmd_whoami(a):
    s = session()
    print(json.dumps(jget(s, "/api/_allauth/browser/v1/auth/session")["data"]["user"], indent=1))


def cmd_search(a):
    s = session()
    r = jget(s, f"/api/challenges/?search={a.query}")
    for c in r.get("results", []):
        print(f"{c['id']:>5}  {c['category']['name']:<22} {c['difficulty']}  {c['name']}"
              f"   [{c['event']['name']}]   solved={c['solved_by_user']}")


def cmd_show(a):
    s = session()
    c = jget(s, f"/api/challenges/{a.id}/")
    print(json.dumps(c, indent=1, ensure_ascii=False))
    inst = jget(s, f"/api/challenges/{a.id}/instance/")
    if inst:
        print("\n--- instance ---")
        print("status:", inst.get("status"), "expires_in:", inst.get("expires_in"))
        print(inst.get("description") or "")


def cmd_instance(a):
    s = session()
    if a.start:
        print(req(s, "PUT", f"/api/challenges/{a.id}/instance/", json={}).text[:400])
    for _ in range(a.wait):
        j = jget(s, f"/api/challenges/{a.id}/instance/")
        print("status:", j.get("status"), "expires_in:", j.get("expires_in"))
        if j.get("status") == "RUNNING":
            print(j.get("description") or "")
            break
        import time
        time.sleep(5)


def cmd_files(a):
    s = session()
    j = jget(s, f"/api/challenges/{a.id}/instance/")
    urls = re.findall(r"href='([^']+)'", j.get("description") or "")
    dest = pathlib.Path(a.dest)
    dest.mkdir(parents=True, exist_ok=True)
    for u in urls:
        name = u.rsplit("/", 1)[-1]
        r = req(s, "GET", u, headers={"Accept": "*/*"})
        data = r.content
        if not data or r.status_code != 200:
            sys.exit(f"tải {name} lỗi: {r.status_code}")
        (dest / name).write_bytes(data)
        (dest / name).chmod(0o755)
        print(f"-> {dest/name}  {len(data)} bytes")
    nc = re.search(r"`nc ([\w.\-]+) (\d+)`", j.get("description") or "")
    if nc:
        print(f"nc {nc.group(1)} {nc.group(2)}")


def cmd_submit(a):
    s = session()
    r = req(s, "POST", "/api/submissions/", json={"challenge": int(a.id), "flag": a.flag})
    print(r.status_code, r.text[:400])
    c = jget(s, f"/api/challenges/{a.id}/")
    print("solved_by_user:", c.get("solved_by_user"))


def cmd_events(a):
    s = session()
    for e in jget(s, "/api/events/").get("results", []):
        print(f"{e['id']:>4}  {e['name']}")


def main():
    ap = argparse.ArgumentParser(description="CyLab Security Academy CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("whoami").set_defaults(f=cmd_whoami)
    p = sub.add_parser("search"); p.add_argument("query"); p.set_defaults(f=cmd_search)
    p = sub.add_parser("show"); p.add_argument("id"); p.set_defaults(f=cmd_show)
    p = sub.add_parser("instance"); p.add_argument("id"); p.add_argument("--start", action="store_true")
    p.add_argument("--wait", type=int, default=1); p.set_defaults(f=cmd_instance)
    p = sub.add_parser("files"); p.add_argument("id"); p.add_argument("--dest", default="src")
    p.set_defaults(f=cmd_files)
    p = sub.add_parser("submit"); p.add_argument("id"); p.add_argument("flag"); p.set_defaults(f=cmd_submit)
    sub.add_parser("events").set_defaults(f=cmd_events)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
