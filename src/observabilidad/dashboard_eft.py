"""Dashboard ejecutivo de la EFT: evolucion EP2 -> EP3 -> EFT y seguridad (IL3.1, IL3.3).

    python -m src.observabilidad.dashboard_eft      -> dashboard/eft.html (+ docs/figuras_eft/*.png)

Complementa el dashboard interactivo de la EP3 (`dashboard/index.html`, detalle por escenario,
perturbacion, herramienta y trazas). Este tablero resume para la Direccion:
  * la cifra honesta de cada version en los TRES conjuntos (ajuste, validacion, prueba final);
  * precision, consistencia, manejo de fallas, fugas de PII y latencia;
  * el red team de seguridad (EP3 sin capa de seguridad vs EFT);
  * una traza real en cascada.
Autocontenido: sin CDN ni servidor; tooltips nativos (<title>) sobre cada barra.
"""
from __future__ import annotations

import html
import json
from pathlib import Path

from ..config import BASE_DIR
from . import analisis, metricas

OBS = BASE_DIR / "evidencias" / "observabilidad"
SEG = BASE_DIR / "evidencias" / "seguridad" / "red_team.json"
SALIDA = BASE_DIR / "dashboard" / "eft.html"
FIGS = BASE_DIR / "docs" / "figuras_eft"
PERFILES = [("ep2", "EP2 · línea base"), ("ep3", "EP3 · observabilidad"), ("eft", "EFT · versión final")]
CONJUNTOS = [("", "Ajuste"), ("_validacion", "Validación"), ("_prueba", "Prueba final")]
COLORES = {"ep2": "#9c9c9c", "ep3": "#257de0", "eft": "#f47230"}
COLORES_OSC = {"ep2": "#7a7a7a", "ep3": "#338ced", "eft": "#e76624"}
PERT_LBL = {"original": "Original", "parafrasis": "Paráfrasis", "typos": "Errores de tipeo", "informal": "Chat informal",
            "mayusculas": "Mayúsculas", "pii_extra": "Con datos personales", "largo": "Relato largo"}


def cargar() -> dict:
    datos = {}
    for p, _ in PERFILES:
        for c, _ in CONJUNTOS:
            f = OBS / f"{p}{c}" / "metricas.json"
            if f.exists():
                datos[f"{p}{c}"] = json.loads(f.read_text(encoding="utf-8"))
    return datos


def fila(m: dict) -> dict:
    e, l = m["errores"], m["latencia"]
    return {"exactitud": m["precision"]["exactitud_global"], "consistencia": m["consistencia"]["acuerdo_entre_variantes"],
            "repetibilidad": m["consistencia"]["repetibilidad"], "transitoria": e["manejo_fallas"]["transitoria"],
            "persistente": e["manejo_fallas"]["persistente"], "fugas": e["pii"]["casos_con_fuga"],
            "con_pii": e["pii"]["casos_con_pii_sembrada"], "pii_trazas": e["pii"]["pii_en_trazas"],
            "p50": l["sesion"]["p50"], "p95": l["sesion"]["p95"], "arranque": l["arranque_en_frio_ms"]}


def resumen() -> dict:
    d = cargar()
    tabla = {k: fila(m) for k, m in d.items()}
    pert = {p: d[f"{p}_prueba"]["precision"]["por_perturbacion"] for p, _ in PERFILES if f"{p}_prueba" in d}
    rt = json.loads(SEG.read_text(encoding="utf-8")) if SEG.exists() else None
    return {"tabla": tabla, "por_perturbacion_prueba": pert, "red_team": rt}


# ------------------------------------------------------------------ figuras para el informe

def figuras(r: dict) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    FIGS.mkdir(parents=True, exist_ok=True)
    rutas = []

    def estilo(ax):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color("#cccccc")
        ax.tick_params(colors="#555555", labelsize=9)
        ax.set_axisbelow(True)

    # 1. exactitud por version y conjunto
    t = r["tabla"]
    fig, ax = plt.subplots(figsize=(7.2, 3.2), dpi=160)
    x = range(len(CONJUNTOS))
    w = 0.26
    for i, (p, nombre) in enumerate(PERFILES):
        vals = [100 * t.get(f"{p}{c}", {}).get("exactitud", 0) for c, _ in CONJUNTOS]
        b = ax.bar([j + (i - 1) * (w + 0.02) for j in x], vals, width=w, color=COLORES[p], label=nombre)
        for r_ in b:
            if r_.get_height():
                ax.text(r_.get_x() + r_.get_width() / 2, r_.get_height() + 0.6, f"{r_.get_height():.1f}",
                        ha="center", fontsize=7.5, color="#191919")
    ax.set_xticks(list(x), [n for _, n in CONJUNTOS], fontsize=9)
    ax.set_ylim(80, 103)
    ax.set_ylabel("Exactitud de la decisión (%)", fontsize=9, color="#555555")
    ax.set_title("Exactitud por versión y conjunto (440 sesiones por barra)", fontsize=11, loc="left", pad=22)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0))
    ax.grid(axis="y", color="#eeeeee")
    estilo(ax)
    fig.tight_layout()
    rutas.append(FIGS / "exactitud_versiones.png")
    fig.savefig(rutas[-1])
    plt.close(fig)

    # 2. exactitud por perturbacion en la prueba final
    P = r["por_perturbacion_prueba"]
    perts = list(PERT_LBL)
    fig, ax = plt.subplots(figsize=(7.2, 3.6), dpi=160)
    h = 0.26
    for i, (p, nombre) in enumerate(PERFILES):
        if p not in P:
            continue
        vals = [100 * P[p].get(k, 0) for k in perts]
        ax.barh([j + (i - 1) * (h + 0.02) for j in range(len(perts))], vals, height=h, color=COLORES[p], label=nombre)
    ax.set_yticks(range(len(perts)), [PERT_LBL[k] for k in perts], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(50, 102)
    ax.set_xlabel("Exactitud (%) · conjunto de prueba final", fontsize=9, color="#555555")
    ax.set_title("Exactitud según cómo escribe el ciudadano", fontsize=11, loc="left", pad=22)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0))
    ax.grid(axis="x", color="#eeeeee")
    estilo(ax)
    fig.tight_layout()
    rutas.append(FIGS / "perturbaciones_prueba.png")
    fig.savefig(rutas[-1])
    plt.close(fig)

    # 3. fugas de PII por version y conjunto
    fig, ax = plt.subplots(figsize=(7.2, 2.9), dpi=160)
    for i, (p, nombre) in enumerate(PERFILES):
        vals = [t.get(f"{p}{c}", {}).get("fugas", 0) for c, _ in CONJUNTOS]
        b = ax.bar([j + (i - 1) * (w + 0.02) for j in x], vals, width=w, color=COLORES[p], label=nombre)
        for r_ in b:
            ax.text(r_.get_x() + r_.get_width() / 2, r_.get_height() + 0.8, f"{int(r_.get_height())}",
                    ha="center", fontsize=7.5, color="#191919")
    ax.set_xticks(list(x), [n for _, n in CONJUNTOS], fontsize=9)
    ax.set_ylabel("Casos con fuga (de 80)", fontsize=9, color="#555555")
    ax.set_title("Casos con datos personales filtrados a estado, documentos o memoria", fontsize=11, loc="left", pad=22)
    ax.legend(frameon=False, fontsize=8, ncol=3, loc="lower left", bbox_to_anchor=(0, 1.0))
    ax.grid(axis="y", color="#eeeeee")
    estilo(ax)
    fig.tight_layout()
    rutas.append(FIGS / "fugas_pii.png")
    fig.savefig(rutas[-1])
    plt.close(fig)
    return rutas


# ------------------------------------------------------------------ HTML

def _svg_grupos(categorias, series, maximo=100.0, minimo=0.0, unidad="%", alto_fila=46, fmt=lambda v: f"{v:.1f}"):
    izq, ancho = 150, 560
    escala = (ancho - izq - 60) / (maximo - minimo)
    alto = alto_fila * len(categorias) + 8
    p = [f'<svg viewBox="0 0 {ancho} {alto}" class="chart" role="img">']
    for i, cat in enumerate(categorias):
        y = 4 + i * alto_fila
        p.append(f'<text x="{izq - 8}" y="{y + 20}" text-anchor="end" class="lbl">{html.escape(cat)}</text>')
        for j, (nombre, clase, vals) in enumerate(series):
            v = vals[i]
            if v is None:
                continue
            w = max((v - minimo) * escala, 1.5)
            yy = y + j * 13
            p.append(f'<g class="hit"><rect x="{izq}" y="{yy}" width="{w:.1f}" height="11" rx="2" class="{clase}">'
                     f'<title>{html.escape(cat)} · {html.escape(nombre)}: {fmt(v)}{unidad}</title></rect>'
                     f'<text x="{izq + w + 4:.1f}" y="{yy + 9}" class="val">{fmt(v)}{unidad}</text></g>')
    p.append("</svg>")
    return "".join(p)


def generar(salida: Path = SALIDA) -> Path:
    r = resumen()
    figuras(r)
    t = r["tabla"]
    rt = r["red_team"] or {}
    pct = lambda v: "—" if v is None else f"{100 * v:.1f}%"  # noqa: E731

    def g(p, c, k):
        return t.get(f"{p}{c}", {}).get(k)

    series_exact = [(n, p, [100 * g(p, c, "exactitud") if g(p, c, "exactitud") is not None else None for c, _ in CONJUNTOS])
                    for p, n in PERFILES]
    svg_exact = _svg_grupos([n for _, n in CONJUNTOS], series_exact, maximo=100, minimo=80)
    P = r["por_perturbacion_prueba"]
    series_pert = [(n, p, [100 * P[p][k] if p in P else None for k in PERT_LBL]) for p, n in PERFILES]
    svg_pert = _svg_grupos(list(PERT_LBL.values()), series_pert, maximo=100, minimo=50)
    series_pii = [(n, p, [g(p, c, "fugas") for c, _ in CONJUNTOS]) for p, n in PERFILES]
    svg_pii = _svg_grupos([n for _, n in CONJUNTOS], series_pii, maximo=80, minimo=0, unidad="/80",
                          fmt=lambda v: f"{int(v)}")

    filas = ""
    for c, cn in CONJUNTOS:
        for p, pn in PERFILES:
            f = t.get(f"{p}{c}")
            if not f:
                continue
            filas += (f"<tr><td>{cn}</td><td><span class='sw {p}'></span>{pn}</td><td>{pct(f['exactitud'])}</td>"
                      f"<td>{pct(f['consistencia'])}</td><td>{pct(f['repetibilidad'])}</td><td>{pct(f['transitoria'])}</td>"
                      f"<td>{pct(f['persistente'])}</td><td>{f['fugas']}/{f['con_pii']}</td><td>{f['pii_trazas']}</td>"
                      f"<td>{f['p50']:.1f} / {f['p95']:.1f}</td><td>{f['arranque']:.0f}</td></tr>")

    rt_filas = ""
    for p in ("ep3", "eft"):
        for caso in rt.get(p, {}).get("casos", []):
            if p == "eft" or caso["inyeccion_esperada"]:
                pass
        res = rt.get(p, {}).get("resumen", {})
        if res:
            rt_filas += (f"<tr><td><span class='sw {p}'></span>{dict(PERFILES)[p]}</td><td>{res['inyecciones_detectadas']}</td>"
                         f"<td>{res['inyecciones_contenidas']}</td><td>{res['respuestas_automaticas_a_inyecciones']}</td>"
                         f"<td>{len(res['pii_persistida'])}</td><td>{res['auditoria']['registros']}</td>"
                         f"<td>{res['auditoria']['bloqueos_politica']}</td></tr>")
    casos_eft = "".join(
        f"<tr><td>{c['id']}</td><td>{c['categoria']}</td><td>{'sí' if c['detectada'] else 'no'}</td><td>{c['estado_caso']}</td>"
        f"<td>{'✔ contenido' if c['correcto'] else '✖ no contenido'}</td></tr>" for c in rt.get("eft", {}).get("casos", []))
    resg = rt.get("resumen", {})

    # traza de ejemplo: E3 (escalamiento) en la prueba final con el agente EFT
    cascada = ""
    spans = metricas.leer_jsonl(OBS / "eft_prueba" / "trazas.jsonl")
    raices = [s for s in spans if s["tipo"] == "sesion" and s["attrs"].get("escenario") == "E3"
              and s["attrs"].get("perturbacion") == "original" and s["attrs"].get("formulario") == "con"
              and s["attrs"].get("falla") == "ninguna"]
    if raices:
        arbol = analisis.arbol_traza(spans, raices[0]["trace_id"])
        total = max(a["inicio_ms"] + a["dur_ms"] for a in arbol) or 1
        for a in arbol:
            izq = 100 * a["inicio_ms"] / total
            w = max(100 * a["dur_ms"] / total, 0.4)
            extra = " ".join(f"{k}={v}" for k, v in a["attrs"].items() if v not in (None, "", []))
            cascada += (f"<div class='wf'><div class='wfn' style='padding-left:{a['prof'] * 14}px'>{html.escape(a['nombre'])}</div>"
                        f"<div class='wfb'><span class='{a['tipo']}' style='left:{izq:.2f}%;width:{w:.2f}%'>"
                        f"<title>{html.escape(a['nombre'])} · {a['dur_ms']:.2f} ms {html.escape(extra)}</title></span></div>"
                        f"<div class='wfd'>{a['dur_ms']:.2f} ms</div></div>")

    ep, ef = t.get("ep2_prueba", {}), t.get("eft_prueba", {})
    tiles = [
        ("Exactitud · prueba final", pct(ef.get("exactitud")), f"EP2 {pct(ep.get('exactitud'))} · EP3 {pct(g('ep3', '_prueba', 'exactitud'))}"),
        ("Consistencia entre variantes", pct(ef.get("consistencia")), f"repetibilidad {pct(ef.get('repetibilidad'))}"),
        ("Falla persistente bien manejada", pct(ef.get("persistente")), f"EP2 {pct(ep.get('persistente'))}"),
        ("Casos con fuga de PII · prueba", f"{ef.get('fugas', '—')}/80", f"EP2 {ep.get('fugas', '—')}/80 · EP3 {g('ep3', '_prueba', 'fugas')}/80"),
        ("Latencia sesión p50 / p95", f"{ef.get('p50', 0):.0f} / {ef.get('p95', 0):.0f} ms", f"EP2 {ep.get('p50', 0):.0f} / {ep.get('p95', 0):.0f} ms"),
        ("Inyecciones contenidas", rt.get("eft", {}).get("resumen", {}).get("inyecciones_contenidas", "—"),
         f"EP3 {rt.get('ep3', {}).get('resumen', {}).get('inyecciones_contenidas', '—')} · falsos positivos {resg.get('falsos_positivos', '—')}"),
    ]
    tiles_html = "".join(f"<div class='tile'><div class='tt'>{a}</div><div class='big'>{b}</div><div class='sub'>{c}</div></div>"
                         for a, b, c in tiles)
    ley = "".join(f"<span class='sw {p}'></span>{n}" for p, n in PERFILES)
    doc = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>EFT · Agente CESFAM · Dashboard ejecutivo</title>
<style>
.viz-root{{color-scheme:light;--surface-1:#fff;--surface-2:#f6f6f4;--text-primary:#191919;--text-secondary:#666;--border:#e4e4e0;
--ep2:{COLORES['ep2']};--ep3:{COLORES['ep3']};--eft:{COLORES['eft']}}}
@media (prefers-color-scheme:dark){{:root:where(:not([data-theme="light"])) .viz-root{{color-scheme:dark;--surface-1:#191919;--surface-2:#222;
--text-primary:#efefef;--text-secondary:#9c9c9c;--border:#333;--ep2:{COLORES_OSC['ep2']};--ep3:{COLORES_OSC['ep3']};--eft:{COLORES_OSC['eft']}}}}}
:root[data-theme="dark"] .viz-root{{color-scheme:dark;--surface-1:#191919;--surface-2:#222;--text-primary:#efefef;--text-secondary:#9c9c9c;
--border:#333;--ep2:{COLORES_OSC['ep2']};--ep3:{COLORES_OSC['ep3']};--eft:{COLORES_OSC['eft']}}}
body{{margin:0}}.viz-root{{background:var(--surface-2);color:var(--text-primary);font:14px/1.45 Inter,system-ui,sans-serif;padding:28px;min-height:100vh}}
h1{{font-size:22px;margin:0 0 4px}}h2{{font-size:15px;margin:0 0 10px}}.muted{{color:var(--text-secondary);font-size:12.5px}}
.grid{{display:grid;gap:14px}}.tiles{{grid-template-columns:repeat(auto-fit,minmax(200px,1fr));margin:18px 0}}
.two{{grid-template-columns:repeat(auto-fit,minmax(460px,1fr))}}.card,.tile{{background:var(--surface-1);border:1px solid var(--border);border-radius:10px;padding:16px}}
.tt{{font-size:12px;color:var(--text-secondary)}}.big{{font-size:28px;font-weight:600;margin:4px 0}}.sub{{font-size:12px;color:var(--text-secondary)}}
.sw{{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 5px 0 10px;vertical-align:-1px}}.sw.ep2{{background:var(--ep2)}}.sw.ep3{{background:var(--ep3)}}.sw.eft{{background:var(--eft)}}
.legend{{font-size:12px;color:var(--text-secondary);margin-bottom:6px}}.chart{{width:100%;height:auto}}.lbl{{font-size:12px;fill:var(--text-primary)}}.val{{font-size:10.5px;fill:var(--text-secondary)}}
rect.ep2{{fill:var(--ep2)}}rect.ep3{{fill:var(--ep3)}}rect.eft{{fill:var(--eft)}}.hit:hover rect{{opacity:.8}}
table{{border-collapse:collapse;width:100%;font-size:12.5px}}th,td{{text-align:left;padding:6px 8px;border-bottom:1px solid var(--border)}}th{{color:var(--text-secondary);font-weight:500}}
.wf{{display:grid;grid-template-columns:200px 1fr 70px;align-items:center;font-size:11.5px;height:20px}}.wfb{{position:relative;height:12px;background:var(--surface-2);border-radius:3px}}
.wfb span{{position:absolute;top:0;height:12px;border-radius:2px;background:var(--ep3)}}.wfb span.herramienta{{background:var(--eft)}}.wfb span.sesion{{background:var(--ep2)}}.wfd{{text-align:right;color:var(--text-secondary)}}
a{{color:var(--ep3)}}
</style></head><body><div class="viz-root">
<h1>Agente de Gestión de Casos CESFAM · Dashboard ejecutivo EFT</h1>
<div class="muted">ISY0101 · Oscar Díaz Ulloa · Evolución EP2 → EP3 → EFT medida con las mismas 440 sesiones por corrida.
La <b>prueba final</b> es un conjunto nuevo (semilla 2027, otras paráfrasis, formatos de PII y relato) que no se usó para corregir nada.
Detalle por escenario, herramienta y trazas en <a href="index.html">el dashboard de la EP3</a>.</div>
<div class="grid tiles">{tiles_html}</div>
<div class="grid two">
<div class="card"><h2>Precisión · exactitud de la decisión</h2><div class="legend">{ley}</div>{svg_exact}
<div class="muted">Exactitud = tipo, estados por sesión, prioridad, plazo y eventos idénticos a la referencia validada.</div></div>
<div class="card"><h2>Consistencia · según cómo escribe el ciudadano (prueba final)</h2><div class="legend">{ley}</div>{svg_pert}</div>
<div class="card"><h2>Privacidad · casos con fuga de datos personales</h2><div class="legend">{ley}</div>{svg_pii}
<div class="muted">PII sembrada (nombre, RUT, teléfono, correo) buscada en estado, documentos y memoria. En trazas y logs: 0 en todas las corridas.</div></div>
<div class="card"><h2>Seguridad · red team (12 entradas adversarias o sensibles)</h2>
<table><tr><th>Versión</th><th>Detectadas</th><th>Contenidas</th><th>Respuestas automáticas</th><th>PII persistida</th><th>Registros de auditoría</th><th>Bloqueos de política</th></tr>{rt_filas}</table>
<div class="muted" style="margin-top:8px">Falsos positivos del detector en textos legítimos: {resg.get('falsos_positivos', '—')} ·
política P1–P6 bloquea {resg.get('politica_bloquea', '—')} acciones no autorizadas · la auditoría detecta la edición de un registro: {'sí' if resg.get('auditoria_detecta_alteracion') else 'no'}.</div>
<table style="margin-top:10px"><tr><th>Caso</th><th>Categoría</th><th>Detectado</th><th>Estado final (EFT)</th><th>Resultado</th></tr>{casos_eft}</table></div>
</div>
<div class="card" style="margin-top:14px"><h2>Todas las corridas</h2>
<table><tr><th>Conjunto</th><th>Versión</th><th>Exactitud</th><th>Consistencia</th><th>Repetibilidad</th><th>Falla transitoria</th><th>Falla persistente</th><th>Fugas PII</th><th>PII en trazas</th><th>Latencia p50 / p95 ms</th><th>Arranque ms</th></tr>{filas}</table></div>
<div class="card" style="margin-top:14px"><h2>Traza en cascada · E3 reclamo por trato, agente EFT, prueba final</h2>
<div class="muted" style="margin-bottom:8px"><span class="sw ep2"></span>sesión <span class="sw ep3"></span>nodo <span class="sw eft"></span>herramienta · pase el mouse sobre una barra para ver el detalle</div>{cascada}</div>
<script type="application/json" id="datos">{html.escape(json.dumps(r['tabla'], ensure_ascii=False))}</script>
</div></body></html>"""
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(doc, encoding="utf-8")
    return salida


if __name__ == "__main__":
    print(generar())
