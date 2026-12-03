# Analisis de registros — ep3_prueba

## F1 · Fallos silenciosos tras falla persistente  (severidad: ok)

- **Valor:** 0/114 sesiones con herramienta caida cierran sin escalar
- **Detalle:** `{}`

## F2 · Errores de herramientas (inyectados) y alertas emitidas  (severidad: media)

- **Valor:** 389 spans con error; 87 alertas de contingencia
- **Detalle:** `{"por_herramienta": {"registrar_caso": 157, "actualizar_estado_caso": 93, "crear_tarea": 80, "redactar_documento": 59}, "logs_error": {"registrar_caso": 190, "actualizar_estado_caso": 115, "crear_tarea": 98, "redactar_documento": 73}}`

## F3 · Cuellos de botella de latencia  (severidad: media)

- **Valor:** 0 sesiones > 10x mediana (46.9 ms); max 195 ms
- **Detalle:** `{"aporte_tiempo": {"nodo:ejecutar": 0.222, "nodo:cierre": 0.067, "herramienta:actualizar_estado_caso": 0.057, "herramienta:buscar_normativa": 0.047, "nodo:recuperar_contexto": 0.032, "herramienta:redactar_documento": 0.027}, "atipicos": [], "cache_normativa": {"miss": 308, "hit": 126}}`

## F4 · Decisiones que cambian con la redaccion de la entrada  (severidad: ok)

- **Valor:** 0 variantes discrepan de la referencia
- **Detalle:** `{"campos": {}, "casos": []}`

## F5 · PII que sobrevive a la anonimizacion  (severidad: alta)

- **Valor:** 37 casos con fuga
- **Detalle:** `{"formatos": {"7654-3210": 35, "234 5678": 20, "maria gonzalez soto": 18}}`

## F6 · Abstencion del RAG por tipo de entrada  (severidad: info)

- **Valor:** tasa de abstencion por perturbacion
- **Detalle:** `{"original": 0.143, "parafrasis": 0.143, "typos": 0.143, "informal": 0.143, "mayusculas": 0.143, "pii_extra": 0.143, "largo": 0.143}`
