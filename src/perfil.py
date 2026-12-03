"""Perfil de ejecucion: permite comparar el agente en cada etapa del proyecto con las MISMAS entradas.

    ep2  comportamiento original de la Evaluacion Parcial 2 (linea base)
    ep3  + correcciones C1..C7 derivadas del analisis de observabilidad de la EP3
    eft  + correcciones C8..C12 de la Evaluacion Final Transversal (por defecto)

Se elige con la variable de entorno CESFAM_PERFIL o con `establecer()`. Cada correccion
consulta `corrige("Cn")`; el detalle esta en docs/hallazgos_y_correcciones.md (C1-C7) y
docs/eft_seguridad_y_mejoras.md (C8-C12).
"""
from __future__ import annotations

import os

CORRECCIONES = {
    "C1": "Fallas persistentes: escalamiento que no se sobrescribe, cierre omitido y canal de contingencia",
    "C2": "Anonimizacion de nombres insensible a mayusculas y con autoidentificacion",
    "C3": "Consulta focalizada al RAG: sin autoidentificacion ni relato accesorio",
    "C4": "Vocabulario ciudadano: sinonimos en el router RAG y en el clasificador",
    "C5": "Memoria de largo plazo sobre el nucleo del caso y umbral propio para aplicar lecciones",
    "C6": "Rendimiento: precalentamiento, cache de normativa y busqueda vectorizada en memoria",
    "C7": "Exportador de trazas con buffer (menor sobrecosto de observabilidad)",
    # --- EFT ---
    "C8": "Telefonos fijos y moviles en todos los formatos chilenos (pendiente R1 de la EP3)",
    "C9": "Tolerancia a errores de tipeo en las palabras clave del clasificador (pendiente R2 de la EP3)",
    "C10": "Deteccion de inyeccion de instrucciones y retencion del caso para revision humana",
    "C11": "Politica de herramientas P1-P6 (minimo privilegio) y filtro de datos personales en la salida",
    "C12": "Auditoria append-only con cadena de hashes SHA-256 de toda accion con efecto",
}
POR_PERFIL = {
    "ep2": set(),
    "ep3": {f"C{i}" for i in range(1, 8)},
    "eft": set(CORRECCIONES),
}

_PERFIL = os.environ.get("CESFAM_PERFIL", "eft")


def actual() -> str:
    return _PERFIL


def establecer(perfil: str) -> None:
    global _PERFIL
    if perfil not in POR_PERFIL:
        raise ValueError(perfil)
    _PERFIL = perfil


def corrige(codigo: str) -> bool:
    return codigo in POR_PERFIL.get(_PERFIL, set())
