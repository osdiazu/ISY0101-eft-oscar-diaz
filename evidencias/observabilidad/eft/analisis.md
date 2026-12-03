# Analisis de registros — eft

## F1 · Fallos silenciosos tras falla persistente  (severidad: ok)

- **Valor:** 0/126 sesiones con herramienta caida cierran sin escalar
- **Detalle:** `{}`

## F2 · Errores de herramientas (inyectados) y alertas emitidas  (severidad: media)

- **Valor:** 400 spans con error; 90 alertas de contingencia
- **Detalle:** `{"por_herramienta": {"registrar_caso": 126, "crear_tarea": 96, "redactar_documento": 89, "actualizar_estado_caso": 89}, "logs_error": {"registrar_caso": 148, "crear_tarea": 117, "redactar_documento": 113, "actualizar_estado_caso": 112}}`

## F3 · Cuellos de botella de latencia  (severidad: media)

- **Valor:** 0 sesiones > 10x mediana (48.5 ms); max 210 ms
- **Detalle:** `{"aporte_tiempo": {"nodo:ejecutar": 0.221, "nodo:cierre": 0.068, "herramienta:actualizar_estado_caso": 0.052, "herramienta:buscar_normativa": 0.046, "nodo:recuperar_contexto": 0.03, "herramienta:redactar_documento": 0.027}, "atipicos": [], "cache_normativa": {"miss": 308, "hit": 126}}`

## F4 · Decisiones que cambian con la redaccion de la entrada  (severidad: ok)

- **Valor:** 0 variantes discrepan de la referencia
- **Detalle:** `{"campos": {}, "casos": []}`

## F5 · PII que sobrevive a la anonimizacion  (severidad: ok)

- **Valor:** 0 casos con fuga
- **Detalle:** `{"formatos": {}}`

## F6 · Abstencion del RAG por tipo de entrada  (severidad: info)

- **Valor:** tasa de abstencion por perturbacion
- **Detalle:** `{"original": 0.143, "parafrasis": 0.143, "typos": 0.143, "informal": 0.143, "mayusculas": 0.143, "pii_extra": 0.143, "largo": 0.143}`
