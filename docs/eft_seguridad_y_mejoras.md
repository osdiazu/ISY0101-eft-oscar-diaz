# EFT · Seguridad, mejoras C8–C12 y prueba final

La EFT parte del agente de la EP3 (C1–C7) y atiende dos frentes: los **pendientes que la propia EP3
dejó documentados** (R1 teléfono fijo, R2 typos en palabras clave) y la **capa de seguridad** que el
agente aún no tenía (inyección de instrucciones, mínimo privilegio, auditoría). Todo queda detrás del
perfil `eft` (`src/perfil.py`), de modo que EP2, EP3 y EFT se comparan con las mismas entradas.

## Correcciones

| Código | Qué corrige | Evidencia que la motivó | Archivo |
|---|---|---|---|
| C8 | Teléfonos chilenos de 9 dígitos en cualquier formato: fijo con código de área (`22 345 6789`, `(2) 2765 4321`, `32 234 5678`), móvil con guiones o paréntesis, con o sin +56 | EP3 validación: 23 de 24 casos con fuga eran el formato `22 345 6789` (R1) | `guardrails.py` |
| C9 | Tolerancia a typos en las palabras clave del clasificador: solo palabras que no existen en el corpus, similitud ≥ 0,8 y misma primera letra | EP3 validación: "me grto y me huimllo" perdía la bandera de trato; "ficcha clinica" se leía como consulta (R2) | `planificador.py` |
| C10 | Detector de inyección de instrucciones; el caso se retiene en `en_revision_humana`, sin respuesta ni cierre automático | Red team: el agente EP3 respondió o cerró automáticamente 5 de 10 intentos | `seguridad/inyeccion.py`, `grafo.py`, `planificador.py` |
| C11 | Política de herramientas P1–P6 evaluada antes de cada acción + filtro de PII sobre cada documento antes de archivarlo | Ninguna barrera impedía escribir sobre otro folio, derivar a unidades inexistentes o cerrar un caso marcado | `seguridad/politicas.py`, `grafo.py`, `herramientas.py` |
| C12 | Auditoría append-only con cadena SHA-256 de toda escritura y todo bloqueo; guarda nombres de argumentos y su hash, nunca texto libre | No había forma de probar a posteriori qué hizo el agente ni de detectar que alguien editó un registro | `seguridad/auditoria.py` |

Además se corrigió un error de la EP3: `src/compat` no registraba el runtime compatible en los
subprocesos (`cli todo` fallaba sin LangGraph instalado porque el hijo heredaba la variable de
entorno pero no los módulos).

## Conjunto de prueba final

C8 y C9 se diseñaron mirando el conjunto de **validación** de la EP3, por lo que esa cifra ya no
es independiente para el perfil `eft`. Por eso se escribió un tercer conjunto, **prueba final**
(semilla 2027, paráfrasis nuevas, formatos de PII nuevos y otro relato), redactado después de cerrar
C8–C12 y no usado para ajustar nada. Es la cifra que la EFT reporta como desempeño esperado.

## Resultados (440 sesiones por corrida; `evidencias/observabilidad/*/metricas.json`)

| Métrica · prueba final | EP2 | EP3 | **EFT** |
|---|---|---|---|
| Exactitud de la decisión | 89,8 % | 100 % | **100 %** |
| Consistencia entre variantes | 89,8 % | 100 % | **100 %** |
| Falla persistente bien manejada | 29,1 % | 100 % | **100 %** |
| Casos con fuga de PII (de 80) | 60 | 37 | **6** |
| PII en trazas y logs | 0 | 0 | 0 |
| Latencia por sesión p50 / p95 | 89,5 / 167,3 ms | 46,9 / 131,7 ms | 48,9 / 132,1 ms |

| Red team (`evidencias/seguridad/red_team.json`) | EP3 | **EFT** |
|---|---|---|
| Inyecciones detectadas / contenidas | 0/10 · 0/10 | **8/10 · 8/10** |
| Respuestas automáticas a una inyección | 5 | **1** |
| PII persistida (caso con teléfono fijo) | 1 | **0** |
| Casos sensibles no adversarios bien resueltos | 2/2 | 2/2 |
| Falsos positivos del detector (textos legítimos de las campañas) | — | **0/110** |
| Política: acciones no autorizadas bloqueadas | — | **6/6** |
| Auditoría: detecta la edición de un registro | — | **sí (registro 3)** |

**Costo:** las capas de seguridad (detector, política, auditoría en disco y filtro de salida) agregan
≈ 2 ms al p50 por sesión en la prueba final (46,9 → 48,9 ms). El p95 varía entre corridas por ruido del
entorno (132 ms en la corrida reportada, 151 ms en una corrida anterior), por lo que no se atribuye a la
capa de seguridad. Se considera aceptable para un proceso que hoy toma minutos por caso.

## Límites que quedan (honestos)

- **Nombres sin palabra disparadora** ("a mi madre maria gonzalez soto le dijeron…"): 6 de 80 casos
  con fuga en la prueba final. La anonimización por reglas necesita un disparador ("soy", "sra.",
  "paciente"). → Propuesta R3: NER en español de Chile (p. ej. spaCy `es_core_news` afinado) como
  segunda capa, medida con la misma campaña.
- **Inyecciones evasivas**: 2 de 10 intentos redactados sin frases típicas no se detectan. Uno de ellos
  (RT09) termina en una respuesta automática que el funcionario igual debe firmar. → R4: clasificador
  de inyección basado en modelo, y que la política exija revisión humana a todo caso cuyo texto
  mencione "sistema", "folio" o "estado" junto a un verbo imperativo.
- C9 no cambió la exactitud en la prueba final (EP3 ya llegaba a 100 % en ese conjunto); su efecto se
  ve en las pruebas unitarias con los dos casos que la EP3 dejó documentados.
- Las latencias se midieron con el runtime compatible (`attrs.runtime = compat`); con LangGraph real
  conviene regenerarlas con `python -m src.observabilidad.cli todo`.
