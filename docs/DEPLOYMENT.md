# Publicación de Peregrino

El Worker sirve `frontend/dist` según `wrangler.jsonc`. Render usa la rama `feat/foundation-phase-1`, raíz `backend` y comprobación `/health` según `render.yaml`. Los vínculos reales de despliegue se administran en cada proveedor. El frontend consulta la API si se compila con `VITE_API_URL` y recurre al catálogo estático ante fallos o una versión antigua. Sin esa variable, usa directamente el respaldo.

Validar la rama con pytest, npm ci, npm test, npm run build, calidad del catálogo y los tres motores Playwright. Después de integrar, comparar el JSON público, los servicios de la API y los recursos JavaScript servidos con el resultado esperado. Una respuesta 200 del sitio no identifica la revisión desplegada. Mantener el plan gratuito y la lista de orígenes permitidos.

Los cron de GitHub requieren que el workflow exista en la rama predeterminada. El reporte del lunes a las 08:00 de El Salvador guarda resultados durante 30 días. Revisar alertas de enlaces y horarios con más de 180 días. Registrar fuentes y fechas en una PR antes de publicar correcciones. Los errores de acceso a sitios externos se revisan manualmente. El workflow no edita el directorio.
