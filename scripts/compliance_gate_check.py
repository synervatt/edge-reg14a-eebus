#!/usr/bin/env python3
"""
Compliance-Gate-Check — ADR-COMPLIANCE-GATE-001 / SYN-30.
Portabel: läuft in synervatt-control (mit Katalog) UND in Schwester-Repos (ohne).

Modus A (Katalog vorhanden, docs/memory/COMPLIANCE_CATALOG.yml):
  BLOCKING 1: Schema-Lint (Pflichtfelder, status-Werte, eindeutige IDs).
  BLOCKING 2: Trigger-Pfad-PR -> 'Compliance:'-Annotation mit im Katalog EXISTIERENDER ID (oder N_A).
Modus B (kein Katalog -> Schwester-Repo):
  BLOCKING: Trigger-Pfad-PR -> 'Compliance:'-Annotation mit FORMGERECHTER ID
            (^ISO-A. | ^CRA-(I.|II.|Art.) | ^EN18031-) oder N_A. ID-Existenz prüft zentral der Sentinel.
WARN (nicht-blockierend): COVERED ohne evidence; Trigger-Erkennung nicht möglich.
Exit 0 = pass, 1 = blocking failure.
"""
import os, re, sys, subprocess

CATALOG = "docs/memory/COMPLIANCE_CATALOG.yml"
TRIGGER_PREFIX = ("migrations/",)
TRIGGER_NAME = re.compile(r"(auth|pki|crl|tls|mtls|ota|token|keycloak|secret|ingress|firewall|audit)", re.I)
ID_FORMAT = re.compile(r"^(ISO-A\.|CRA-(I\.|II\.|Art\.)|EN18031-)")
VALID_STATUS = {"COVERED", "PARTIAL", "GAP", "N_A"}
REQ = {"id", "framework", "title", "status", "applicability"}
ANNO = re.compile(r"^\s*Compliance:\s*(.+?)\s*$", re.I | re.M)

def err(m):  print(f"::error::COMPLIANCE-GATE BLOCK: {m}")
def warn(m): print(f"::warning::COMPLIANCE-GATE WARN: {m}")
def info(m): print(f"[compliance-gate] {m}")
def sh(*a):  return subprocess.run(a, capture_output=True, text=True)

def lint_catalog():
    """Return (blocking_list, ids_set) in Modus A; (None, None) wenn kein Katalog (Modus B)."""
    if not os.path.exists(CATALOG):
        info("kein lokaler Katalog -> Format-Check-Modus (Schwester-Repo)")
        return [], None
    import yaml
    try:
        doc = yaml.safe_load(open(CATALOG, encoding="utf-8"))
    except Exception as e:
        err(f"{CATALOG} nicht parsebar: {e}"); return ["parse"], set()
    blocking, ids = [], set()
    for c in (doc or {}).get("controls", []):
        missing = REQ - set(c)
        if missing: blocking.append(f"Control {c.get('id','?')}: Pflichtfelder fehlen {sorted(missing)}")
        if c.get("status") not in VALID_STATUS:
            blocking.append(f"Control {c.get('id','?')}: status '{c.get('status')}' ungültig")
        cid = c.get("id")
        if cid in ids: blocking.append(f"Doppelte Control-ID {cid}")
        ids.add(cid)
        if c.get("status") == "COVERED" and not c.get("evidence"):
            warn(f"{cid}: COVERED ohne evidence")
    for b in blocking: err(b)
    return blocking, ids

def changed_files():
    base = os.environ.get("GITHUB_BASE_REF") or os.environ.get("COMPLIANCE_BASE")
    if not base:
        info("kein Base-Ref (kein PR) -> Trigger-Check übersprungen"); return None, None
    sh("git", "fetch", "--quiet", "--depth=200", "origin", base)
    d = sh("git", "diff", "--name-only", f"origin/{base}...HEAD")
    if d.returncode != 0:
        warn("git diff fehlgeschlagen -> Trigger-Check nicht blockierend"); return None, base
    return [f for f in d.stdout.splitlines() if f.strip()], base

def annotation_tokens(base):
    parts = [os.environ.get("PR_BODY", "")]
    if base:
        log = sh("git", "log", f"origin/{base}..HEAD", "--format=%B")
        if log.returncode == 0: parts.append(log.stdout)
    toks = []
    for m in ANNO.findall("\n".join(parts)):
        toks += [t for t in re.split(r"[\s,]+", m.strip()) if t]
    return toks

def main():
    fails, ids = lint_catalog()
    if ids == set() and fails:   # Modus A mit kaputtem Katalog
        pass

    files, base = changed_files()
    if files is not None:
        triggered = [f for f in files if f.startswith(TRIGGER_PREFIX) or TRIGGER_NAME.search(f)]
        if triggered:
            info(f"Trigger-Fläche berührt: {triggered}")
            toks = annotation_tokens(base)
            if not toks:
                err("PR berührt sicherheitsrelevante Pfade, aber keine 'Compliance:'-Annotation gefunden. "
                    "Ergänze z.B. 'Compliance: CRA-I.5' oder 'Compliance: N_A' in PR-Body/Commit.")
                fails.append("no-annotation")
            else:
                if ids is None:   # Modus B: Format prüfen
                    bad = [t for t in toks if t != "N_A" and not ID_FORMAT.match(t)]
                    kind = "formwidrig (erwartet ISO-A./CRA-/EN18031- oder N_A)"
                else:             # Modus A: Existenz prüfen
                    bad = [t for t in toks if t != "N_A" and t not in ids]
                    kind = "nicht im Katalog"
                if bad:
                    err(f"Compliance-Annotation-ID(s) {kind}: {bad}."); fails.append("bad-id")
                else:
                    info(f"Annotation OK: {toks}")

    if fails:
        print("::error::Compliance-Gate BLOCKING: siehe Meldungen oben."); sys.exit(1)
    info("Compliance-Gate: PASS")

if __name__ == "__main__":
    main()
