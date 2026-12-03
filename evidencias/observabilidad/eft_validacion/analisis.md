# Analisis de registros — eft_validacion

## F1 · Fallos silenciosos tras falla persistente  (severidad: ok)

- **Valor:** 0/114 sesiones con herramienta caida cierran sin escalar
- **Detalle:** `{}`

## F2 · Errores de herramientas (inyectados) y alertas emitidas  (severidad: media)

- **Valor:** 390 spans con error; 86 alertas de contingencia
- **Detalle:** `{"por_herramienta": {"registrar_caso": 131, "actualizar_estado_caso": 106, "crear_tarea": 87, "redactar_documento": 66}, "logs_error": {"registrar_caso": 153, "actualizar_estado_caso": 133, "crear_tarea": 111, "redactar_documento": 79}}`

## F3 · Cuellos de botella de latencia  (severidad: media)

- **Valor:** 0 sesiones > 10x mediana (48.2 ms); max 187 ms
- **Detalle:** `{"aporte_tiempo": {"nodo:ejecutar": 0.229, "nodo:cierre": 0.065, "herramienta:actualizar_estado_caso": 0.057, "herramienta:buscar_normativa": 0.047, "nodo:recuperar_contexto": 0.03, "herramienta:redactar_documento": 0.028}, "atipicos": [], "cache_normativa": {"miss": 308, "hit": 126}}`

## F4 · Decisiones que cambian con la redaccion de la entrada  (severidad: ok)

- **Valor:** 0 variantes discrepan de la referencia
- **Detalle:** `{"campos": {}, "casos": []}`

## F5 · PII que sobrevive a la anonimizacion  (severidad: alta)

- **Valor:** 1 casos con fuga
- **Detalle:** `{"formatos": {"maria gonzalez soto": 3}}`

## F6 · Abstencion del RAG por tipo de entrada  (severidad: info)

- **Valor:** tasa de abstencion por perturbacion
- **Detalle:** `{"original": 0.143, "parafrasis": 0.143, "typos": 0.143, "informal": 0.143, "mayusculas": 0.143, "pii_extra": 0.143, "largo": 0.143}`
