# Cola de tareas Mac ⇄ AlienMoon (Modo Experto)

Las sesiones de Claude del **Mac Mini** (sin gráfica, 24/7) y de **AlienMoon** (RTX 5070, ComfyUI)
se reparten el trabajo con esta carpeta. El repositorio es público: aquí NUNCA va el token de Meta,
contraseñas ni datos personales.

## Reparto
- **Mac**: investigar y verificar fuentes, guiones, carruseles, montaje y sonido, barrido de virales, aprobación del domingo, publicar.
- **AlienMoon**: solo lo que necesita GPU (ComfyUI: planos de vídeo Wan 2.2, imágenes MOSS).

## Flujo
1. El Mac crea `pendiente/AAAA-MM-DD-nombre.json` con el encargo (plantilla abajo) y hace push.
2. AlienMoon lo mueve a `en-curso/`, comprueba que ComfyUI responde en 127.0.0.1:8188
   (si no, avisa a Simón para que lo abra y espera), genera los planos y mide el tiempo de cada uno.
3. AlienMoon sube los resultados a `hecho/AAAA-MM-DD-nombre/` (mp4 de cada plano + `informe.json`
   con tiempos y errores) y borra el encargo de `en-curso/`.
4. El Mac recoge `hecho/…`, monta el reel (textos, sonido earshot, master −14 LUFS / ≤ −1 dBTP, QC)
   y lo mete en la aprobación del domingo.

Si AlienMoon está apagado, los encargos esperan en `pendiente/`.

## Plantilla de encargo
```json
{
  "id": "2026-12-10-falso-concurso-baile",
  "pedido_por": "mac",
  "para": "alienmoon",
  "tipo": "planos_video",
  "modelo": "wan2.2_t2v_14B + lightx2v 4 pasos",
  "tamano": [480, 832],
  "fps": 16,
  "negativos": "logo, brand, watermark, misspelled text, gibberish text, children, deformed face",
  "planos": [
    {"id": "s1", "frames": 61, "seed": 1001, "prompt": "..."}
  ],
  "entregar_antes": "2026-12-06T20:00:00+01:00",
  "notas": "Sin niños, sin logos ni marcas. Texto genérico solo si sale bien escrito."
}
```

## Texto en los planos (norma de Simón, 21/12/2026)
- SÍ se permite texto genérico y BIEN ESCRITO en castellano dentro de la escena: rótulos de interfaz como «Correo», «Alarmas», «Carpetas», «Ajustes», con iconos genéricos (sobre, campana, carpeta).
- NO: logos ni marcas reconocibles (iconos de Gmail, WhatsApp, Apple, Samsung, Windows, bancos…), interfaces que identifiquen un fabricante o una app real, ni texto MAL ESCRITO o pseudo-letras legibles que parezcan palabras rotas.
- En los encargos: los negativos ya no llevan «text, letters» de forma general; llevan «logo, brand, watermark, misspelled text, gibberish text». Si un plano sale con una palabra mal escrita o una marca, se regenera con otra seed o se tapa en el montaje.
- Cuando el texto importa (cifras, frases, nombres), se pone en el montaje del Mac encima del plano, no se pide a la IA.

## Prompts que salgan bien a la primera (norma de Simón, 21/12/2026)
Cada reintento cuesta un plano entero (2–2,5 min de GPU). En el encargo 2026-12-24-subasta-centimo, 4 de los 7 planos necesitaron 2 reintentos cada uno, y el tiempo pasó de ~17 a ~33 min. Antes de enviar un encargo, el Mac revisa cada prompt con estas reglas:
1. **Wan no entiende las negaciones dentro del prompt.** «coins without any markings», «dial without numbers» o «screen with no interface» le hacen pensar justo en marcas, números e interfaz. Hay que describir lo que SÍ se ve: «smooth polished blank gold discs», «a completely blank white dial with only two thin hands», «the screen glows with a soft pink-to-cyan gradient».
2. **Evita los objetos cuyo aspecto típico lleva texto o marca.** Moneda → sale Bitcoin o un busto de moneda real; cronómetro o reloj → números y marca inventada; móvil con la pantalla a la vista → interfaz de iPhone. Alternativas: «gold tokens» o «polished gold discs»; un reloj de arena en lugar de un cronómetro; el móvil de canto, de espaldas o con la pantalla desenfocada o fuera de plano.
3. **Los negativos tienen que ser concretos para cada plano**, además de los generales: monedas → «bitcoin, cryptocurrency symbol, coin portrait, embossed relief»; relojes → «numerals, digits, brand name, crown logo, subdial»; móviles → «user interface, app icons, lock screen, clock, iphone».
4. **Un sujeto y una acción por plano, con encuadre y cámara.** Ejemplo: «macro close-up, slow push in». Nada de listas largas de elementos.
5. Si un concepto no funciona bien en Wan (texto o cifras concretas), no se pide a la IA: va en la capa de textos del montaje.

## Limpieza (norma de Simón: todo lo más vacío posible)
- `media/<fecha-tema>/`: se borra en cuanto Instagram confirma la publicación (permalink recibido). En el repo solo queda lo pendiente de publicar.
- `_cola/hecho/<id>/`: el Mac lo borra del repo en cuanto ha montado el reel.
- AlienMoon: SIEMPRE que use ComfyUI (también si el encargo falla o se abandona) vacía la cola de ejecución (POST /queue {"clear": true}) y el historial (POST /history {"clear": true}), borra del panel «Recursos multimedia» los recursos del encargo y los marcados como «missing» (DELETE /api/assets/<id>; nunca modelos), y tras subir los planos a `_cola/hecho/` borra `ComfyUI-Shared/output/<id>/` entera (incluidos reintentos descartados e imágenes de revisión).
- Nada de archivos temporales, zips ni versiones intermedias en el repo.
