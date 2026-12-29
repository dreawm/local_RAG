"""Genera data/raw/guia_apartamento.pdf: un documento de prueba FICTICIO.

El contenido es inventado (sin copyright ni datos personales). Sirve para
probar chunking y búsqueda con un PDF que tenga varias secciones, listas y
una tabla. Ejecutar desde la raíz del repo:

    python scripts/crear_guia_pdf.py
"""

from pathlib import Path

import pymupdf

HTML = """
<h1>Guía del huésped · Apartamento Mirador del Puerto</h1>
<p>Bienvenido al Apartamento Mirador del Puerto. Esta guía reúne todo lo que necesitas
saber durante tu estancia: horarios, normas de la casa, cómo funcionan los
electrodomésticos y qué hacer en caso de emergencia. Te recomendamos leerla el primer día.</p>

<h2>1. Llegada y salida</h2>
<p>El check-in se realiza a partir de las 15:00. Si llegas antes, puedes dejar el equipaje
en la consigna de la planta baja, que abre de 9:00 a 21:00. Las llaves están en una caja
de seguridad junto a la puerta; el código te lo enviamos por mensaje el día de llegada.</p>
<p>El check-out es a las 11:00. Antes de salir, deja las llaves dentro de la caja de
seguridad, cierra las ventanas y apaga el aire acondicionado. Si necesitas salir más tarde,
escríbenos con al menos 24 horas de antelación: el late check-out hasta las 14:00 cuesta
20 euros y depende de la disponibilidad.</p>

<h2>2. Normas de la casa</h2>
<ul>
<li>No se permite fumar dentro del apartamento ni en el balcón.</li>
<li>Se admiten mascotas pequeñas (hasta 10 kg) con un suplemento de 15 euros por estancia.
Los animales no pueden subirse a los sofás ni a las camas.</li>
<li>El horario de silencio es de 22:00 a 8:00. Los vecinos agradecen que se respete.</li>
<li>No se permiten fiestas ni eventos, ni más personas de las indicadas en la reserva.</li>
<li>Separa la basura: orgánico, envases, papel y vidrio. Los contenedores están en la esquina
de la calle.</li>
</ul>

<h2>3. Wifi y electrodomésticos</h2>
<p>La red wifi se llama MiradorPuerto_5G y la contraseña está en la tarjeta del recibidor.
Si la conexión falla, desenchufa el router del salón durante diez segundos y vuelve a
enchufarlo; tarda unos dos minutos en recuperar la señal.</p>
<p>La lavadora está en el armario de la cocina. Usa el programa de 40 grados para la ropa
normal y añade el detergente en el cajón izquierdo. El lavavajillas tiene pastillas en el
mueble bajo el fregadero. La vitrocerámica se bloquea si se pulsa la llave durante tres
segundos: para desbloquearla, vuelve a pulsar la llave el mismo tiempo.</p>

<h2>4. Precios de servicios extra</h2>
<table border="1" cellpadding="4">
<tr><th>Servicio</th><th>Precio</th><th>Cómo pedirlo</th></tr>
<tr><td>Limpieza adicional</td><td>35 euros</td><td>Mensaje con 1 día de antelación</td></tr>
<tr><td>Cambio de sábanas</td><td>15 euros</td><td>Mensaje antes de las 12:00</td></tr>
<tr><td>Cuna de viaje</td><td>Gratis</td><td>Indicarlo en la reserva</td></tr>
<tr><td>Parking</td><td>12 euros/día</td><td>Recepción del edificio</td></tr>
</table>

<h2>5. Transporte y alrededores</h2>
<p>La parada de autobús más cercana está a 200 metros, en la avenida del Puerto. La línea 7
lleva al centro histórico en unos 15 minutos y la línea 22 va al aeropuerto. Los taxis se
pueden pedir por teléfono o encontrar en la parada frente al mercado.</p>
<p>A cinco minutos andando hay un supermercado que abre todos los días de 8:00 a 22:00, una
farmacia y varias cafeterías. La playa de la Caleta está a diez minutos a pie bajando por
la calle de las Escaleras.</p>

<h2>6. Emergencias</h2>
<p>En caso de emergencia llama al 112. El botiquín está en el baño, en el armario sobre el
lavabo, y el extintor junto a la puerta de entrada. Si se va la luz, el cuadro eléctrico
está detrás de la puerta de la cocina: sube el interruptor general. Para cualquier
incidencia con el apartamento, escríbenos por mensaje a cualquier hora.</p>
"""

CSS = "* {font-family: sans-serif; font-size: 11pt;} h1 {font-size: 18pt;} h2 {font-size: 14pt;}"


def main() -> None:
    destino = Path(__file__).resolve().parents[1] / "data" / "raw" / "guia_apartamento.pdf"
    story = pymupdf.Story(html=HTML, user_css=CSS)
    escritor = pymupdf.DocumentWriter(str(destino))
    pagina = pymupdf.paper_rect("a4")
    area = pagina + (50, 50, -50, -50)  # márgenes de 50 pt
    hay_mas = True
    while hay_mas:
        disp = escritor.begin_page(pagina)
        hay_mas, _ = story.place(area)
        story.draw(disp)
        escritor.end_page()
    escritor.close()
    print("Creado:", destino)


if __name__ == "__main__":
    main()
