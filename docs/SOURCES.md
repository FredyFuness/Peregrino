# Fuentes y verificación de datos

## Historial del directorio inicial de San Miguel

- https://diocesisdesanmiguelsv.org/vicaria-reina-de-la-paz/
- https://diocesisdesanmiguelsv.org/vicaria-san-miguel-arcangel/
- https://diocesisdesanmiguelsv.org/vicaria-divino-salvador-del-mundo/
- https://diocesisdesanmiguelsv.org/vicaria-juan-pablo-ii/

Las 20 incorporaciones del directorio son **registros de parroquias**, no horarios de misa confirmados. Los teléfonos pueden haber cambiado. Se omitieron parroquias fuera del departamento de San Miguel aunque aparezcan en esas vicarías.

## Horarios

- Sagrada Familia, colonia Belén: información aportada por colaborador local; pendiente de corroboración oficial.
- Catedral Reina de la Paz: horarios habituales aportados por colaborador con enlaces a publicaciones; existen discrepancias en horarios dominicales, que se muestran separados.
- Otras parroquias: horarios no disponibles todavía; no inferir a partir de retransmisiones, horarios de apertura ni anuncios de celebraciones extraordinarias.

## Facebook y otras redes

Usar publicaciones de cuentas parroquiales identificables, preferiblemente recientes y con una tabla explícita de horarios **habituales**. Registrar URL, fecha de publicación, fecha de revisión y tipo de misa (presencial, retransmisión o evento puntual). Un anuncio de una misa extraordinaria no constituye horario semanal. Como ejemplo de por qué importa la fecha, una publicación de Quelepa de septiembre de 2026 advierte que ese domingo no se celebraría una misa habitual de las 6:30 a. m.: https://www.findglocal.com/SV/San-Miguel/101155347922976/Parroquia-Inmaculada-Concepci%C3%B3n-de-Mar%C3%ADa-Oficial

## Próximos pasos

1. Confirmar horarios semanales directamente con parroquias y Facebook oficial.
2. Guardar la fecha de comprobación y las fuentes por cada horario en PostgreSQL.
3. Extender la investigación por departamento, evitando duplicados.
4. Agregar mapa con coordenadas comprobadas, sin geocodificar a ciegas.

## Horarios históricos encontrados (no verificados actualmente)

- Guía «Horario de Misas en San Miguel, El Salvador 2022»: https://misas.uachatec.com.mx/horario-de-misas-en-san-miguel/ . Contiene horarios de Catedral y Sagrada Familia. Se registran como referencias históricas alternativas, nunca como horarios confirmados.
- La guía menciona una «Parroquia Inmaculada Concepción» sin identificar de forma inequívoca su ubicación en el texto accesible. **No** se asignaron sus horarios a la parroquia de colonia Carrillo ni a la de Quelepa para evitar confundir templos homónimos.
- Publicación de Quelepa (04/09/2026): https://www.findglocal.com/SV/San-Miguel/101155347922976/Parroquia-Inmaculada-Concepci%C3%B3n-de-Mar%C3%ADa-Oficial . Advierte que el domingo correspondiente no habría misa de las 06:30; no prueba un horario semanal actual.

### Revisión de Facebook

La búsqueda pública de publicaciones con horarios para otras parroquias de San Miguel no permitió obtener suficientes horarios recurrentes atribuibles con certeza a cada templo. Se mantienen pendientes, en vez de copiar horarios de parroquias homónimas de San Salvador.


## Revisión nacional del 16 de diciembre de 2026

Cada ficha conserva su identificador. Las dos copias del catálogo contienen las mismas fuentes. La fecha de consulta pertenece al campo verificado y una página sin fecha de publicación la conserva desconocida. Las referencias comunitarias anteriores permanecen en el historial de Git. Las vistas públicas exigen evidencia documental del servicio.

La diócesis de Santiago de María aporta parroquias de Usulután y San Miguel. Las fichas preexistentes se conciliaron por nombre, distrito y advocación, incluidas las variantes de títulos catedralicios. La confirmación del templo no certifica horarios, teléfonos actuales ni acceso nocturno. Solo se incorporó un par de coordenadas procedente de una ruta enlazada por la parroquia San Juan de la Cruz. Las demás búsquedas en Maps están etiquetadas como búsquedas.

La web vigente de San Benito difiere de un boletín de 2023 en las confesiones de lunes y sábado. Se tomó el horario actual del sitio parroquial. En los Heraldos se usaron los bloques con sede identificada. La misa del primer sábado de Apopa se distingue de las recurrentes semanales. La ficha temporal de Nochebuena reproduce la hora del título del anuncio escolar y advierte la discrepancia con el campo «todo el día». No se extrapolaron misas de Semana Santa.

Para actualizar: cambiar el JSON canónico con la fuente original, tipo de servicio, descripción y fecha real de revisión. Usar valid_from y valid_until para eventos temporales. Comprobar identidad territorial y publicar a través de una PR revisada. No importar horarios de redes automáticamente.

La Catedral Metropolitana publica las tablas de misa y confesiones como dos imágenes. La parroquia Nuestra Señora de los Ángeles, Sonsonate, refiere una misa de las 07:00 en su sección de confesiones que no aparece en su lista dominical. Se conserva esa discrepancia en la ficha.
