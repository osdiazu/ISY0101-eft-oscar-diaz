# Analisis de registros — ep2_prueba

## F1 · Fallos silenciosos tras falla persistente  (severidad: alta)

- **Valor:** 85/117 sesiones con herramienta caida cierran sin escalar
- **Detalle:** `{"respondido": 50, "derivado": 8, "en_seguimiento": 16, "pendiente_antecedentes": 11}`

## F2 · Errores de herramientas (inyectados) y alertas emitidas  (severidad: media)

- **Valor:** 326 spans con error; 0 alertas de contingencia
- **Detalle:** `{"por_herramienta": {"registrar_caso": 124, "crear_tarea": 75, "actualizar_estado_caso": 75, "redactar_documento": 52}, "logs_error": {"registrar_caso": 124, "crear_tarea": 75, "actualizar_estado_caso": 75, "redactar_documento": 52}}`

## F3 · Cuellos de botella de latencia  (severidad: alta)

- **Valor:** 1 sesiones > 10x mediana (89.5 ms); max 5231 ms
- **Detalle:** `{"aporte_tiempo": {"nodo:ejecutar": 0.228, "nodo:recuperar_contexto": 0.137, "herramienta:buscar_normativa": 0.074, "nodo:cierre": 0.055, "herramienta:actualizar_estado_caso": 0.035, "herramienta:redactar_documento": 0.018}, "atipicos": [{"trace": "554355469ea64c76", "dur_ms": 5230.611, "escenario": "E1"}], "cache_normativa": {"off": 452}}`

## F4 · Decisiones que cambian con la redaccion de la entrada  (severidad: alta)

- **Valor:** 10 variantes discrepan de la referencia
- **Detalle:** `{"campos": {"estados": 6, "eventos": 10}, "casos": ["E7/parafrasis/con: estados, eventos", "E7/parafrasis/sin: estados, eventos", "E3/pii_extra/con: eventos", "E4/pii_extra/con: estados, eventos", "E3/pii_extra/sin: eventos", "E4/pii_extra/sin: estados, eventos", "E3/largo/con: eventos", "E4/largo/con: estados, eventos", "E3/largo/sin: eventos", "E4/largo/sin: estados, eventos"]}`

## F5 · PII que sobrevive a la anonimizacion  (severidad: alta)

- **Valor:** 60 casos con fuga
- **Detalle:** `{"formatos": {"7654-3210": 54, "valentina rojas araya": 54, "maria gonzalez soto": 53, "234 5678": 32, "luis alberto vera": 32, "ignacio herrera pino": 28}}`

## F6 · Abstencion del RAG por tipo de entrada  (severidad: info)

- **Valor:** tasa de abstencion por perturbacion
- **Detalle:** `{"original": 0.1, "parafrasis": 0.2, "typos": 0.1, "informal": 0.1, "mayusculas": 0.1, "pii_extra": 0.0, "largo": 0.0}`
