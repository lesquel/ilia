# Modulo de codigo: cursos y despliegue del grupo

## Cambios visuales (copia de mejoras)

Aplicar estos archivos en la raiz de ilia-modulo-mejoras, rama victor/mejoras-modulo-presentacion, basada en la implementacion de Agenda 3.2 (7758166). No aplicar el parche de interfaz sobre main o sobre docs/aula-4-3-4-4-topologia-balanceo: esas revisiones contienen un modulo anterior sin todos los servicios y migraciones de agenda.

- Inicio de estudiante e instructor: tarjetas por curso, con inicial/color de ILIA y numero de ejercicios.
- Un curso agrupa por UUID, nunca solo por nombre. Tareas locales antiguas se conservan.
- Dentro del curso: fecha ascendente y desempate por ID; sin fecha al final. Numeracion estable cuando se filtra.
- Controles de filtro por iconos con nombre accesible, tooltip y estado seleccionado.
- Instructor: tablero/portapapeles y formulario en pagina completa, dos columnas en escritorio y una en movil. No hay dialogo con scroll interno.
- Estudiante: recorrido lateral de tareas, consigna y editor conservando historial y pegados.
- No se cambian tablas, migraciones ni contratos de entrega, reportes o eventos.

## Comprobar en Windows

Desde la carpeta del modulo dentro de ilia-modulo-mejoras:

```powershell
php artisan config:clear
php artisan view:clear
php artisan route:list --path=modulo
php artisan test
```

phpunit.xml fuerza SQLite en memoria y evita que las pruebas usen la copia persistente. No ejecutar migrate:fresh sobre la base de demostracion.

Iniciar Laravel desde esta misma copia (si no esta ejecutandose):

```powershell
php artisan serve --host=127.0.0.1 --port=8010
```

La API oficial de desarrollo y Expo deben corresponder tambien a ilia-modulo-mejoras, como se configuro previamente. No reiniciar ni reemplazar los nodos de PostgreSQL y RustFS del grupo para probar el aspecto visual.

Revision funcional: abrir con estudiante e instructor; comprobar agrupacion, fechas, tareas sin curso, filtros, navegacion y una entrega con historial. Comprobar que otro instructor no puede abrir un curso ajeno por URL. Las pruebas nuevas cubren orden, numeracion, cursos con nombre repetido y permisos.

## Por que no aparece en el despliegue de Luis

El modulo es una aplicacion Laravel independiente. Los backend del diagrama son FastAPI. El Dockerfile del cliente solo construye apps/mobile y sus Compose no arrancan Laravel, ni sus procesos de agenda.

El boton CodeModuleButton devuelve null cuando no existe EXPO_PUBLIC_CODE_MODULE_URL o cuando EXPO_PUBLIC_CODE_MODULE_AUTH_MODE no es ilia. En la revision a2c83ff el Dockerfile del cliente y los build args no proporcionan esas variables. Un pull o un reinicio no agrega variables a una exportacion web ya construida.

Ademas, main contiene la integracion anterior del modulo, mientras que la agenda de esta copia esta en la rama de Victor. Antes del despliegue deben integrar la version probada, incluidas las rutas oficiales de cursos de FastAPI y las migraciones de agenda; no basta copiar las vistas nuevas a main.

## Parche preparatorio de nodos (entrega separada)

El parche de nodos agrega build args opcionales para la URL y el modo del modulo y permite proporcionar ILIA_CODE_MODULE_SHARED_SECRET a las dos API. Deja el acceso desactivado por defecto y no contiene claves. No levanta un servidor Laravel ni modifica los env actuales.

Antes de activar, el grupo debe elegir donde correra el servicio Laravel compartido. No se necesita un modulo con SQLite distinto en cada laptop: produciria tareas y entregas separadas. Si se replicara Laravel, las replicas tendrian que compartir datos, sesiones y almacenamiento. La opcion inicial mas simple es un unico servicio Laravel del grupo accesible desde el proxy, con almacenamiento persistente y respaldado.

Mantener las funciones actuales: Luis cliente/proxy, Carlos y Bryan API, Victor PostgreSQL/archivos. El servidor Laravel es un servicio backend adicional que el diagrama actual todavia no incluye; su ubicacion y URL no deben inventarse ni confundirse con apps/api.

## Condiciones de una integracion funcional

1. Un mismo codigo del modulo y de los endpoints de intercambio/cursos en las ramas que se despliegan.
2. Laravel activo, base persistente migrada, procesos agenda:publicar y agenda:consumir activos con RabbitMQ. Sin consumir eventos, las tareas pueden quedar pendientes de aparecer en la agenda.
3. Una clave de intercambio comun entre las dos API y Laravel, distinta del secreto JWT. No publicarla ni pegarla en un informe.
4. Una URL del modulo alcanzable por el navegador y una URL de API alcanzable desde el servidor Laravel. localhost apunta al propio equipo/contenedor, no a Victor o a Luis.
5. Respetar la politica de transporte: el cliente del modulo y la conexion Laravel->API actual solo admiten HTTPS o HTTP localhost. Poner http://100.x.y.z:8010 sin mas NO resuelve la integracion. Se debe preparar HTTPS o una entrada de mismo origen mediante el proxy y verificar cookies, rutas, CSRF y cabeceras. No desactivar estas comprobaciones globalmente.
6. Solo al disponer de esa URL, configurar CODE_MODULE_URL y CODE_MODULE_AUTH_MODE=ilia en el cliente y reconstruir su imagen con docker compose up -d --build. Reiniciar el contenedor sin reconstruir no cambia el JavaScript exportado.
7. Probar con una cuenta oficial instructor: crear tarea en un curso autorizado; procesar publicacion; entrar como estudiante inscrito, resolver y verificar que ambos equipos ven la misma entrega.

## Situacion verificada y limites

El diagrama aportado el 7 de diciembre muestra ambas API con health y ready 200, PostgreSQL accesible y RustFS health 200. Eso demuestra el estado reportado de la infraestructura oficial; no es una prueba de despliegue del modulo Laravel.

Esta entrega modifica la interfaz en la copia de mejoras y prepara la configuracion de compilacion de nodos de forma separada. La conexion distribuida del modulo sigue pendiente de elegir su alojamiento, configurar transporte y ejecutar las pruebas anteriores con el grupo. No se afirma que el modulo ya aparezca en la web de Luis.

## Validacion de esta entrega

Se comprobaron sintaxis JavaScript y diferencias sin errores de espacios. Se incluyeron pruebas de agrupacion, numeracion y autorizacion. En el entorno de preparacion no hay PHP/Composer ni Docker disponibles: la suite Laravel y la revision visual con cuentas reales quedan pendientes de ejecutar en Windows antes de integrar. No se presentan resultados de pruebas no ejecutadas.
