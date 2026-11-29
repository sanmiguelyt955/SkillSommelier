# SkillSommelier 🍷 (español)

**El buscador inteligente de skills.** Le dices qué quieres hacer, en cualquier idioma, y te sirve las mejores skills
(carpetas con `SKILL.md`) de la mejor a la peor, y **lee cada una antes de recomendarla**.

```bash
python3 skillsommelier.py "hacer videos de lanzamiento con música al ritmo"
python3 skillsommelier.py --audit heygen-com/hyperframes/hyperframes
```

- **Revisión de seguridad:**
  - ⛔ **Peligrosas, nunca se recomiendan:** mandan claves a otro lado, ejecutan descargas en la terminal, esconden código, borran archivos, le dicen a la IA que oculte cosas o se salte permisos, o sirven para saltarse protecciones anti-bots.
  - ⚠️ **Hay que revisarlas:** mandan datos de uso, usan sudo o modifican tu terminal.
- **Solo requisitos reales:** la skill es gratis y no pide GPU, pero lo que manda a usar sí puede. Marca 💳 (clave de paga), 🧱 (modelos pesados), 🍎 (solo Mac) o 🪟 (solo Windows) **solo si su `SKILL.md` lo pide**. Esas van aparte **sin perder puntos**.
- **Instalaciones falsas:** millones de instalaciones con pocas estrellas, o la misma skill copiada en muchas cuentas → ⚠️.
- **Tus skills primero.**
- **Fuentes:** skills.sh, SkillsMP, GitHub, `anthropics/skills`, Hacker News y YouTube (`--youtube`).
- **Familia:** si ninguna skill sirve, pregunta a MCPSommelier y a RepoSommelier.

## 🧰 Kit para una meta (los tres buscadores juntos)
`kit.py` convierte una meta en un kit completo: la parte en pasos y en cada paso da **solo lo que hace falta**
(📦 repo, 🔌 conector, 🎓 skill o 🤖 nada si la IA lo hace sola). Respeta tus condiciones: **gratis** y **para monetizar**
(marca ⛔ las licencias no comerciales).
```bash
python3 kit.py "quiero hacer videos animados gratis con IA y publicarlos en YouTube para monetizarlos" --where cloud
```

## bottleneck.py — encuentra tu cuello de botella y el kit que lo arregla

Los tres buscadores ya no solo buscan cuando les pides: `bottleneck.py` lee lo que dices, tus notas o registros y el historial de los buscadores. Encuentra qué te frena o te bloquea, lo ordena y arma con `kit.py` el kit que arregla cada cuello. Detecta 10 tipos:
- cuotas;
- bloqueos de plataforma;
- trabajo manual;
- esperas;
- disco o GPU;
- inicios de sesión;
- no estar encendido 24/7;
- coordinación;
- resultados malos;
- costo.

```
python3 bottleneck.py "Gemini me da 429, cada video lo bajo a mano"     # lo que dices
python3 bottleneck.py --notas ~/notas ~/proyecto/docs                    # lo encuentra en tus notas
python3 bottleneck.py "..." --run 2 --no-gemini                          # y arma el kit de los 2 primeros
```

**Cómo cuenta:**
- Una línea de tus notas solo cuenta si además dice que algo falló. Una nota que solo describe algo no es tu cuello.
- Lo que tú dices pesa 5 veces más.

**Seguridad:**
- Para los bloqueos de plataforma solo busca rutas oficiales o autorizadas. Nunca busca cómo saltarse un bloqueo.
- Solo lee: nunca instala ni ejecuta lo que encuentra.

## solutions.py — varias soluciones excelentes para tu problema

```
python3 solutions.py "YouTube bloquea las descargas desde la nube"
python3 solutions.py "..." --no n8n "de pago"    # «no quiero n8n», «nada de pago»: fuera, y entra la siguiente al mismo nivel
python3 solutions.py "..." --more                # más opciones; recuerda lo que ya te mostró
python3 solutions.py --bottleneck 1 --notas ~/notas
```

Ataca el problema por **caminos distintos**: un conector, tu propio repo, una skill, automatizarlo, una herramienta alternativa, un servidor MCP, una herramienta de comandos, una librería y lo que arregla ese tipo de cuello. De cada camino se queda con la mejor herramienta que funcione.

**Cómo ordena:** de la mejor a la menos buena, pero solo pasan las que están cerca de la mejor (`--gap`, 20 puntos). No baja la vara para rellenar.

**Nunca dice «ya no hay más ideas»:** si se le acaban, busca con otras palabras y otros enfoques, y siempre ofrece `--more`.

**Seguridad:**
- Nunca recomienda material filtrado, cracks ni jailbreaks.
- Para bloqueos de plataforma solo propone rutas oficiales o autorizadas.

**Dos fases (revisión de tu IA), igual que kit.py:**
1. `solutions.py "..." --save cand.json` busca, verifica, guarda todos los candidatos e imprime una hoja de revisión.
2. Tu IA decide qué queda: `solutions.py --from cand.json --review '{"order": [...], "drop": [...], "why": {...}, "add": [...]}'`.

En la lista final, 🔎 es lo encontrado y verificado, y 🧠 son las ideas que agregó la IA.

## improve.py — recomendaciones que no pediste

`python3 improve.py [--notas ...] [--top 3] [--no-check]` lee tus notas y el historial de los buscadores. Sin que preguntes, te dice:
- **El otro día:** qué quedó pendiente y cómo retomarlo.
- **Lo que usas:** qué herramientas tuyas se abandonaron, con el comando para buscar una alternativa.
- **Por si lo ocupamos:** problemas que aparecen en tus notas aunque no los hayas preguntado.
- **Búsquedas viejas:** las que quizá ya tengan algo mejor.
- **Ideas de la nada:**
  - repos que nacieron esta semana sobre tus temas (salta los que crecen demasiado rápido sin licencia y las apps solo de Windows);
  - combinaciones de dos herramientas tuyas que nunca has juntado.

## apis.py (4.º buscador) y reverse.py (ingeniería inversa limpia)

- `apis.py "necesidad"` busca APIs públicas gratis en la lista de public-apis (unas 2,500), primero las que no piden llave. `kit.py`, `solutions.py` y `bottleneck.py` ya las usan como el tipo 🌐 `api`.
- `reverse.py <repo | dueño/repo/skill | url | nombre>`:
  1. Lee el material público.
  2. Agrega tutoriales de «construye tu propio X» y APIs gratis relacionadas.
  3. Con el respaldo de IA escribe una ficha: qué hace, cómo funciona, qué lo hace bueno, cómo haríamos la NUESTRA con nuestras herramientas y sus límites (licencia, nunca copiar código cerrado).
  
  La ficha se guarda en `../Claude/docs/reversa/`.
- `improve.py` ahora también lee la bitácora (`../Claude/registros/errores.jsonl`, que se llena con `herramientas/bitacora.py`). Recomienda arreglar de raíz los errores que se repiten.
