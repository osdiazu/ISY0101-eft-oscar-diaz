"""CLI de observabilidad (EP3) y seguridad (EFT).

    python -m src.observabilidad.cli todo                  # todo el pipeline (~4 min)
    python -m src.observabilidad.cli campana --perfil ep3 --conjunto validacion
    python -m src.observabilidad.cli metricas --dir evidencias/observabilidad/ep3
    python -m src.observabilidad.cli analizar --dir evidencias/observabilidad/ep3
    python -m src.observabilidad.cli escalabilidad
    python -m src.observabilidad.cli dashboard             # genera dashboard/index.html
    python -m src.observabilidad.cli traza --dir evidencias/observabilidad/ep3 --trace <trace_id>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .. import agente  # noqa: F401  (instala el runtime de LangGraph o el compatible)
from . import analisis, campana, escalabilidad, metricas

BASE = campana.SALIDA_DIR
SEMILLAS = {"ajuste": 7, "validacion": 2026, "prueba": 2027}


def _resumen(m: dict) -> str:
    p, c, e, l = m["precision"], m["consistencia"], m["errores"], m["latencia"]
    return (f"exactitud={p['exactitud_global']} consistencia={c['acuerdo_entre_variantes']} "
            f"repetibilidad={c['repetibilidad']} manejo_fallas={e['manejo_fallas']} "
            f"fugas_pii={e['pii']['casos_con_fuga']}/{e['pii']['casos_con_pii_sembrada']} "
            f"latencia_p50={l['sesion']['p50']}ms p95={l['sesion']['p95']}ms arranque={l['arranque_en_frio_ms']}ms")


def main(argv=None):
    for flujo in (sys.stdout, sys.stderr):
        try:
            flujo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="Observabilidad del agente CESFAM (EP3)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("campana")
    c.add_argument("--perfil", choices=["ep2", "ep3", "eft"], default="eft")
    c.add_argument("--conjunto", choices=["ajuste", "validacion", "prueba"], default="ajuste")
    for n in ("metricas", "analizar"):
        s = sub.add_parser(n)
        s.add_argument("--dir", required=True)
    t = sub.add_parser("traza")
    t.add_argument("--dir", required=True)
    t.add_argument("--trace", required=True)
    sub.add_parser("escalabilidad")
    sub.add_parser("dashboard")
    sub.add_parser("todo")
    sub.add_parser("red_team")
    a = ap.parse_args(argv)

    if a.cmd == "campana":
        d = campana.ejecutar(a.perfil, conjunto=a.conjunto, semilla=SEMILLAS[a.conjunto])
        m = metricas.guardar(d)
        analisis.guardar(d)
        print(f"{d.name}: {_resumen(m)}")
    elif a.cmd == "metricas":
        print(json.dumps(metricas.guardar(Path(a.dir)), ensure_ascii=False, indent=2))
    elif a.cmd == "analizar":
        for h in analisis.guardar(Path(a.dir))["hallazgos"]:
            print(f"{h['id']} [{h['severidad']}] {h['titulo']}: {h['valor']}")
    elif a.cmd == "traza":
        spans = metricas.leer_jsonl(Path(a.dir) / "trazas.jsonl")
        for s in analisis.arbol_traza(spans, a.trace):
            print(f"{'  ' * s['prof']}{s['nombre']:<24} +{s['inicio_ms']:>8.2f}ms {s['dur_ms']:>8.2f}ms "
                  f"{s['estado']} {s['attrs'] or ''} {s['error'] or ''}")
    elif a.cmd == "escalabilidad":
        print(json.dumps(escalabilidad.ejecutar(), ensure_ascii=False, indent=2))
    elif a.cmd == "dashboard":
        from . import dashboard

        print(dashboard.generar())
    elif a.cmd == "red_team":
        from ..seguridad import red_team

        print(json.dumps(red_team.guardar()["resumen"], ensure_ascii=False, indent=2))
    elif a.cmd == "todo":
        import subprocess

        # cada campana en un proceso nuevo: el arranque en frio de la 1a sesion se mide limpio
        corridas = [(p, c) for p in ("ep2", "ep3") for c in ("ajuste", "validacion")]
        corridas += [("eft", "ajuste"), ("eft", "validacion"), ("ep2", "prueba"), ("ep3", "prueba"), ("eft", "prueba")]
        for perfil, conjunto in corridas:
            subprocess.run([sys.executable, "-m", "src.observabilidad.cli", "campana", "--perfil", perfil,
                            "--conjunto", conjunto], cwd=campana.BASE_DIR, check=True)
        from ..seguridad import red_team

        red_team.guardar()
        escalabilidad.ejecutar()
        from . import dashboard

        print(dashboard.generar())


if __name__ == "__main__":
    main()
