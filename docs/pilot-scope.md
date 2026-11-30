# Alcance del piloto ILIA

## Qué se entrega en esta etapa

- Uso local de la plataforma en `http://localhost:8080`; no incluye publicación en internet.
- Un recorrido piloto centrado en **IA para preparar tu próxima clase**: inscripción, lecciones, preguntas para practicar, laboratorio con calificación y certificado verificable.
- Copia de pedidos desde las lecciones para pegarlos en Gemini.
- Certificado válido descargable/guardable como PDF, con código de verificación y QR cuando exista una dirección de verificación accesible.
- Pruebas del sitio web en escritorio y en un viewport angosto. La matriz de abajo es la meta de compatibilidad; no significa que se haya probado cada equipo físico.

## Compatibilidad inicial

| Superficie | Meta inicial | Estado de validación |
|---|---|---|
| Web escritorio | Chrome y Edge, versión estable actual y anterior; Safari, versión actual y anterior | Chromium integrado, emulado a 1280 × 900; Edge y Safari no comprobados |
| Web en teléfono | Chrome actual en Android; Safari actual en iOS | Chromium integrado, emulado a 375 × 812, sin desbordamiento horizontal en ficha del curso; falta validar en teléfonos reales y Safari |
| App Android | Android 7 o posterior, según el mínimo del Expo SDK 57 | No hay ADB ni teléfono Android conectado en este entorno |
| App iOS | iOS 16.4 o posterior, según el mínimo del Expo SDK 57 | La compilación y prueba en dispositivo requieren un iPhone o un entorno macOS |

Firefox no queda dentro del soporte comprometido en este piloto. La compatibilidad de Expo es un piso técnico; antes de anunciar soporte estable hay que revisar el recorrido de registro, curso, actividad, certificado y lectura de QR en dispositivos reales representativos.

La ficha del curso usa su plantilla estática correcta para rutas dinámicas. Se alineó el primer render responsive del HTML estático con la hidratación del navegador para resolver la diferencia de dimensiones que producía el aviso React `#418`. La ficha se volvió a abrir en el navegador local; falta revisar en Safari y en dispositivos físicos.

## Actividades del curso piloto

| Actividad | Decisión para el piloto |
|---|---|
| `:::pregunta` con explicación por opción | Incluida; sirve para ensayar durante la lección y no da nota |
| Copiar un pedido para usarlo en la herramienta de IA que prefieras | Incluida; aparece en ejemplos de pedidos, no en respuestas o tablas |
| Laboratorio final | Incluido; conserva la evaluación y los criterios existentes |
| Encontrar errores, armar pedidos por piezas, comparar respuestas y clasificar tarjetas | Se aplaza mientras el piloto use el curso actual; no son requisito de sus lecciones publicadas |
| Preguntas dentro del video, respuesta corta corregida por IA y seguimiento «Para el lunes» | Fase posterior; dependen de contenido, persistencia o validación del evaluador |

No se cambian las lecciones del currículo ni sus criterios de evaluación como parte de esta implementación.

## Fuera del primer piloto

- Hosting público, dominio, TLS, respaldos administrados y disponibilidad para usuarios externos.
- Pagos, checkout y planes de pago; el piloto es gratuito.
- SEO/indexación del catálogo y la landing.
- Cursos adicionales y los interactivos que no exige el recorrido inicial.
- Publicación de aplicaciones en las tiendas y garantía de soporte nativo antes de validar teléfonos reales.
- Prometer que el certificado es oficial o que equivale a una acreditación ministerial/profesional. El certificado acredita el cumplimiento de los criterios de finalización configurados para el curso; el código permite consultar su vigencia.

## Condiciones para ampliar el alcance

1. Probar la matriz de compatibilidad en al menos un Android de gama de entrada y un iPhone soportado.
2. Revisar los recorridos de registro, curso, laboratorio, guardado/impresión PDF y verificación QR en esos dispositivos.
3. Confirmar con la institución la redacción exacta de lo que acredita el certificado antes de usar términos como «oficial».
4. Acordar por separado cualquier despliegue externo, pago, indexación o curso nuevo.
