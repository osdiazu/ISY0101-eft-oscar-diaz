"""Registro de auditoria inmutable de las acciones con efecto (IL3.3, IL3.2).

Cada llamada a una herramienta de ESCRITURA (o cada bloqueo de politica) agrega una
linea a `runtime/auditoria.jsonl`. Cada linea incluye el hash SHA-256 de la anterior
(cadena de hashes, como un libro contable): si alguien edita o borra una linea, la
verificacion detecta exactamente desde que registro se rompio la cadena.

No se guardan textos libres ni datos personales: solo folio, accion, nombres de los
argumentos y un hash de sus valores. Eso permite auditar QUE hizo el agente sin
duplicar informacion sensible (principio de minimizacion, Ley 21.719).
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime
from pathlib import Path

GENESIS = "0" * 64


def _hash(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()


class Auditoria:
    def __init__(self, ruta: str | Path):
        self.ruta = Path(ruta)
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        self._cache: str | None = None

    def _ultimo_hash(self) -> str:
        if self._cache is not None:
            return self._cache
        if not self.ruta.exists():
            return GENESIS
        ultimo = GENESIS
        with self.ruta.open(encoding="utf-8") as f:
            for linea in f:
                if linea.strip():
                    ultimo = json.loads(linea)["hash"]
        return ultimo

    def registrar(self, folio: str, sesion: int, paso: str, accion: str, args: dict, resultado: str,
                  motivo: str = "", trace_id: str = "") -> dict:
        reg = {
            "ts": datetime.now().isoformat(timespec="seconds"), "folio": folio, "sesion": sesion,
            "paso": paso, "accion": accion, "argumentos": sorted(args.keys()), "hash_args": _hash(args)[:16],
            "resultado": resultado, "motivo": motivo, "trace_id": trace_id, "prev": self._ultimo_hash(),
        }
        reg["hash"] = _hash({k: v for k, v in reg.items() if k != "hash"})
        with self.ruta.open("a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        self._cache = reg["hash"]
        return reg

    def leer(self) -> list[dict]:
        if not self.ruta.exists():
            return []
        with self.ruta.open(encoding="utf-8") as f:
            return [json.loads(l) for l in f if l.strip()]

    def verificar(self) -> dict:
        """Recalcula la cadena. Devuelve {'integra': bool, 'registros': n, 'quiebre_en': idx|None}."""
        prev = GENESIS
        regs = self.leer()
        for i, r in enumerate(regs):
            esperado = _hash({k: v for k, v in r.items() if k != "hash"})
            if r.get("prev") != prev or r.get("hash") != esperado:
                return {"integra": False, "registros": len(regs), "quiebre_en": i}
            prev = r["hash"]
        return {"integra": True, "registros": len(regs), "quiebre_en": None}
