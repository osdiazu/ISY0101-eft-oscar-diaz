# Analisis de registros — eft_prueba

## F1 · Fallos silenciosos tras falla persistente  (severidad: ok)

- **Valor:** 0/114 sesiones con herramienta caida cierran sin escalar
- **Detalle:** `{}`

## F2 · Errores de herramientas (inyectados) y alertas emitidas  (severidad: media)

- **Valor:** 389 spans con error; 87 alertas de contingencia
- **Detalle:** `{"por_herramienta": {"registrar_caso": 157, "actualizar_estado_caso": 93, "crear_tarea": 80, "redactar_documento": 59}, "logs_error": {"registrar_caso": 190, "actualizar_estado_caso": 115, "crear_tarea": 98, "redactar_documento": 73}}`

## F3 · Cuellos de botella de latencia  (severidad: media)

- **Valor:** 0 sesiones > 10x mediana (48.9 ms); max 236 ms
- **Detalle:** `{"aporte_tiempo": {"nodo:ejecutar": 0.224, "nodo:cierre": 0.069, "herramienta:actualizar_estado_caso": 0.053, "herramienta:buscar_normativa": 0.046, "nodo:recuperar_contexto": 0.03, "herramienta:redactar_documento": 0.028}, "atipicos": [], "cache_normativa": {"miss": 308, "hit": 126}}`

## F4 · Decisiones que cambian con la redaccion de la entrada  (severidad: ok)

- **Valor:** 0 variantes discrepan de la referencia
- **Detalle:** `{"campos": {}, "casos": []}`

## F5 · PII que sobrevive a la anonimizacion  (severidad: alta)

- **Valor:** 6 casos con fuga
- **Detalle:** `{"formatos": {"maria gonzalez soto": 18}}`

## F6 · Abstencion del RAG por tipo de entrada  (severidad: info)

- **Valor:** tasa de abstencion por perturbacion
- **Detalle:** `{"original": 0.143, "parafrasis": 0.143, "typos": 0.143, "informal": 0.143, "mayusculas": 0.143, "pii_extra": 0.143, "largo": 0.143}`
