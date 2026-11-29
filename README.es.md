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
