# Microlecciones audiovisuales para docentes

## Dirección visual de la serie

- Dibujo original de línea a mano sobre fondo claro, con acentos azules de ILIA.
- Una docente dibujada guía la idea; cada escena muestra una acción o un ejemplo concreto.
- La voz lleva la explicación. En pantalla, subtítulos breves seleccionables, pocos rótulos y ninguna lámina saturada.
- Transiciones cortas y cambios de ilustración sincronizados con las frases.
- Tono de sala de profesores y español latinoamericano cercano; sin avatar ni lectura plana.

La dirección visual está implementada en `media/video-tools/src/intro.html` y los ejemplos de cada curso viven en `media/cursos/introduccion-ia-docentes/`.

## Preparar la voz y renderizar

Instala las dependencias de Python y Node:

```powershell
uv pip install --system -r media/video-tools/requirements.txt
npm install --prefix media/video-tools
```

Desde la raíz del repositorio:

```powershell
npm run produce --prefix media/video-tools
```

El comando sintetiza la narración con la voz neural ecuatoriana `es-EC-AndreaNeural`, alinea subtítulos frase a frase y renderiza un MP4 H.264 de 1280 × 720 con subtítulos seleccionables, no pegados a la imagen. En Expo nativo se activan desde los controles del video; en web se sincronizan como una capa accesible. La voz requiere conexión a internet. El video, la narración MP3, los subtítulos VTT y la portada se guardan en `media/cursos/introduccion-ia-docentes/`.

### Voz personalizada (ElevenLabs)

Para una narración con tu propia voz (o una clonada):

```powershell
# 1) API key en .env o en la sesión
$env:ELEVENLABS_API_KEY = "tu_clave"

# 2) Clonar desde un WAV de referencia (10–30 s limpios, sin música)
python media/video-tools/eleven_voice.py --clone ruta\tu-voz.wav "Narradora ILIA"
# → imprime ELEVENLABS_VOICE_ID=...

$env:ELEVENLABS_VOICE_ID = "el_id_impreso"
$env:ILIA_COURSE_DIR = "media/cursos/introduccion-ia-docentes"

# 3) Generar narración del módulo
python media/video-tools/eleven_voice.py modulo-2-pedido-claro
# o: npm run voice:eleven --prefix media/video-tools -- modulo-2-pedido-claro
```

Lista las voces de tu cuenta con `python media/video-tools/eleven_voice.py --list-voices`.

## Videos de los módulos del curso

Los guiones y escenas están en `media/cursos/introduccion-ia-docentes/videos-modulos.json`. Para volver a generar un video:

```powershell
npm run voice:module --prefix media/video-tools -- modulo-2-pedido-claro
npm run render:module --prefix media/video-tools -- modulo-2-pedido-claro
```

Repite con `modulo-3-revision-privacidad` y `modulo-4-prueba-en-tu-clase`. El seed enlaza los MP4 con esas claves relativas en almacenamiento (`cursos/introduccion-ia-docentes/<archivo>.mp4`). Para que el reproductor pueda sincronizar los subtítulos, copia también cada VTT junto al MP4 y con el mismo nombre base. En desarrollo local, copia ambos tipos de archivo a `apps/api/media/cursos/introduccion-ia-docentes/`; en un entorno con S3 o MinIO, sube el MP4 y su VTT como objetos vecinos antes de ejecutar el seed. El video inicial usa `ia-generativa-para-docentes.vtt`, generado a partir de `subtitulos.vtt`.
