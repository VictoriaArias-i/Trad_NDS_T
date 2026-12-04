# Lecciones para traducir un juego nuevo

Salen de traducir otro juego de NDS con este mismo pipeline. Leer ANTES de extraer nada.

## Reglas que no se saltan
1. **Nada está listo hasta verlo en pantalla.** Que los bytes quepan no basta (`verificar.py` solo comprueba datos). Captura la escena real en un emulador antes de dar algo por bueno.
2. **Medir el ancho real de línea el primer día.** Inyecta textos de 30 a 34 caracteres y mira dónde corta el motor. Cuenta aparte las comillas 「 」 y el ancho en píxeles de cada letra de la fuente. En un juego de ejemplo se supuso 34, luego 33, y era 32.
3. **No rellenes con espacios en medio del texto** para igualar bytes: el motor puede partir palabras. Si admite saltos de línea (0x0A), usa saltos y deja el relleno al final. Prueba las dos cosas antes de decidir.
4. **Ida y vuelta del original.** Inyectar el japonés sin cambios debe dar el archivo idéntico byte a byte. Sin eso no sigas.
5. **Los savestates traen el guion ya cargado.** Cambiar la ROM no cambia lo que ya está en memoria: parchea la RAM del savestate o arranca desde el menú.
6. **Copia de seguridad** antes de sobrescribir `guion_traducido.json` (los scripts ya hacen `.bak`).
7. **Una versión de ROM por hito verificado.** Borra las demás.

## Inventario completo al empezar (no por queja del usuario)
- Tipos de texto: páginas con punteros por línea, texto de bytes fijos sin punteros, e identificadores internos que NO se traducen (nombres de comandos, claves de tablas).
- Busca cadenas (Shift-JIS/UTF-16) en TODOS los archivos y en el ejecutable (arm9): los rótulos de menús suelen estar ahí.
- Lista todos los gráficos con texto (NCGR/NSCR/NCER) y revísalos de una vez: títulos, botones, calendarios, guardado, créditos, placas de nombres.
- Fuente: qué caracteres tiene, ancho por glifo, si es monoespaciada.

## Traducir
- Glosario y tabla de nombres cortos desde el primer día (misma abreviatura en texto, cajas y gráficos).
- Lo que no cabe se reescribe corto a mano; no truncar.
- Decisiones de estilo (honoríficos, dinero, nombres): preguntar una vez y anotarlas.

## Gráficos
- Convierte a matriz de índices de paleta, edita y reescribe. En fondos con degradado copia la columna limpia de al lado, no pongas color plano.
- Si hay tiles compartidos, reserva tiles libres antes de escribir.
- Abrevia antes que usar letra ilegible. Revisa ampliado ×4 antes de inyectar.

## Antes de entregar
- `python verificar.py` sin problemas.
- Capturas del juego: primeras escenas, menús, una escena larga, una página llena, cajas de nombre y botones.
- Lista con ejemplos lo que NO se tradujo; no prometas "todo".
