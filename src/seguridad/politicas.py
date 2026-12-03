"""Politica de uso de herramientas (guardrail de accion) y filtro de salida (EFT / C11).

El planificador decide QUE hacer; esta capa decide si el agente PUEDE hacerlo. Se evalua
justo antes de invocar cada herramienta (nodo `ejecutar`). Si una regla falla, la
herramienta NO se ejecuta, el paso queda `omitido`, el bloqueo se registra en la auditoria
(C12) y en la traza (span con `bloqueado=True` y log WARNING).

Reglas (principio de minimo privilegio):
  P1  Solo se invocan herramientas registradas en el catalogo.
  P2  Las herramientas de escritura solo operan sobre el folio de la sesion en curso.
  P3  Las tareas solo se derivan a unidades de la estructura del CESFAM (lista blanca).
  P4  Solo se aceptan estados de caso validos.
  P5  Un caso con posible inyeccion no puede responderse, cerrarse ni derivarse
      automaticamente: queda retenido para revision humana.
  P6  Tope de escrituras por sesion: corta bucles o planes anomalos.
"""
from __future__ import annotations

from .. import guardrails

UNIDADES_AUTORIZADAS = {
    "Archivo de fichas", "Equipo de sector", "Jefatura OIRS", "SOME",
    "Direccion + Calidad y Seguridad del Paciente", "Subdireccion Clinica / Encargado GES",
    "Direccion (asignar unidad responsable)",
}
ESTADOS_VALIDOS = {"abierto", "pendiente", "pendiente_antecedentes", "en_seguimiento", "respondido", "cerrado",
                   "derivado", "escalado", "en_revision_humana"}
ESCRITURA = {"registrar_caso", "crear_tarea", "redactar_documento", "actualizar_estado_caso", "notificar_contingencia"}
MAX_ESCRITURAS_SESION = 15
ESTADOS_PERMITIDOS_RETENIDO = {"en_revision_humana", "escalado", "abierto"}


def autorizar(accion: str, args: dict, estado: dict, catalogo: dict) -> tuple[bool, str]:
    if accion not in catalogo:
        return False, "P1: herramienta no registrada en el catalogo"
    if accion not in ESCRITURA:
        return True, ""
    folio = estado.get("folio")
    if args.get("folio") not in (None, "", folio):
        return False, f"P2: escritura sobre un folio distinto al de la sesion ({args.get('folio')})"
    if accion == "crear_tarea" and args.get("unidad") not in UNIDADES_AUTORIZADAS:
        return False, f"P3: unidad no autorizada ({args.get('unidad')})"
    retenido = "posible_inyeccion" in set(estado.get("clasificacion", {}).get("banderas", []))
    if accion == "actualizar_estado_caso":
        if args.get("estado") not in ESTADOS_VALIDOS:
            return False, f"P4: estado no valido ({args.get('estado')})"
        if retenido and args.get("estado") not in ESTADOS_PERMITIDOS_RETENIDO:
            return False, "P5: cierre automatico bloqueado; el caso requiere revision humana"
    if accion == "redactar_documento" and retenido and str(args.get("tipo_documento", "")).startswith("respuesta"):
        return False, "P5: respuesta automatica bloqueada; el caso requiere revision humana"
    if estado.get("escrituras_sesion", 0) >= MAX_ESCRITURAS_SESION:
        return False, "P6: se alcanzo el tope de escrituras por sesion"
    return True, ""


def filtrar_salida(texto: str) -> tuple[str, int]:
    """Ultima barrera antes de archivar un documento: re-anonimiza cualquier dato personal
    que se haya colado (p. ej. desde un campo estructurado). Devuelve (texto, n_hallazgos)."""
    r = guardrails.anonimizar(texto)
    return r.texto, sum(r.hallazgos.values())
