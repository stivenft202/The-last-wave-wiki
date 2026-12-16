#!/usr/bin/env python3
# Reordena los datos de la wiki: el texto corrido con números pasa a filas
# etiqueta -> valor (dicts), y la explicación queda como 'nota' breve.
# No cambia valores: solo presentación. Idempotente.
import json, os
BASE = os.path.expanduser('~/workspace/ultima-oleada-wiki/data')

def load(n): return json.load(open(os.path.join(BASE, n)))
def save(n, d): json.dump(d, open(os.path.join(BASE, n), 'w'), ensure_ascii=False, indent=1)

modos = load('modos.json'); mundo = load('mundo.json'); obj = load('objetos.json')
S = modos['supervivencia']; O = modos['oleadas']

# ---------------- SUPERVIVENCIA ----------------
S['inicio']['armas'] = {'Armas de fuego': 'Ninguna al empezar', 'Munición': '0',
                        'Mano': 'Puño', 'nota': 'Igual en los tres niveles de dificultad.'}
S['dificultades']['diferencias_en_supervivencia'] = {
    'Horario y cantidad de noche': 'Ver bloque Noches',
    'Peso de especiales': 'Fácil x0,7 · Normal x1 · Difícil x1,25 (el normal pesa 10)',
    'Estamina al correr': 'Fácil 14/s · Normal 16/s · Difícil 20/s',
    'Curación en cofres de cueva': 'Probabilidad 70% Fácil, 50% Normal, 25% Difícil',
    'Si sale curación': 'Venda 75% o botiquín 25%, x1',
    'Objetos iniciales': 'Solo Fácil: venda + hacha de piedra',
    'nota': 'La dificultad guardada en la partida manda al cargarla.'}
n = S['noches']
n['nota_noche'] = {'Pertenece a': 'El día en que empezó (00:30 del día 7 = noche del día 6)',
                   'Fuera de la ventana': 'No aparecen zombis de noche',
                   'En cueva': 'Este sistema no corre'}
# cantidad: [total, tope] -> filas legibles
for dif, dias in n['cantidad_total_y_tope_simultaneo'].items():
    for k, v in list(dias.items()):
        if isinstance(v, list): dias[k] = f'{v[0]} en total · máx. {v[1]} a la vez'
n.pop('formato', None)
n['crecimiento'] = {'Desde el día 13': '+1 al total cada 7 días (13, 20, 27...)',
                    'Máximo': '+4', 'Tope simultáneo': 'No sube por esto'}
n['aparicion'] = {'Distancia': '260-480 px del jugador, en suelo caminable',
                  'Ritmo': 'Repartidos por la ventana nocturna',
                  'Intervalo mínimo': '4 s',
                  'Si se alcanza el tope': 'Esperan',
                  'nota': 'El intervalo depende del total y de la intensidad senoidal de la noche.'}
n['especiales_por_dia']['explosivo'] = 'desde el día 6 (nace solo, apartado de los demás)'
n['pesos_especiales'] = {
    'Normal': '10', 'Corredor': '2,5 (3,5 desde el día 6)',
    'Hinchado': '1,8 (2,5 desde el día 6)', 'Escupidor': '1,2 (1,8 desde el día 6)',
    'Explosivo': '1,6', 'Tanque': '0,7',
    'Multiplicador por dificultad': 'Fácil x0,7 · Normal x1 · Difícil x1,25',
    'Ejemplo NORMAL día 9+': 'Normal 49,8% · corredor 17,4% · hinchado 12,4% · escupidor 9,0% · explosivo 8,0% · tanque 3,5%'}
n['dia_de_respiro'] = {'Cuándo': 'Un día sorteado en cada semana de 7 días (1-7, 8-14...)',
                       'Zombis esa noche': '1 solo, normal, tope 1',
                       'Dificultades': 'Igual en las tres, sin aviso previo',
                       'nota': 'El sorteo lo fija la semilla del mundo; guardar/cargar no lo cambia.'}

h = S['hambre_salud_estamina']
h['hambre']['correr'] = {'Arranques de carrera': 'Se cuentan al empezar a correr',
                         'Descuento': '-5 de hambre al superar 10 arranques',
                         'Contador': 'Vuelve a 1 tras el descuento'}
h['hambre']['efecto_hambre_baja'] = {'Daño o penalización': 'Ninguno consta en el código',
                                     'Mínimo': 'Baja hasta 1 y ahí se queda'}
h['hambre']['comer_fruta'] = {'Fruta': 'Suma hambre (valor principal) y algo de salud',
                              'Bloqueo': 'Solo si salud Y hambre están al 100%'}
h['salud']['regeneracion'] = {'Automática': 'No hay', 'Dormir': '+50 (tope 100)',
                              'Venda': '+30', 'Botiquín': 'A 100',
                              'Fruta': 'Suma su valor secundario'}
h['estamina']['correr'] = {'Gasto': 'Fácil 14/s · Normal 16/s · Difícil 20/s',
                           'Con botas': '-30% de gasto y +10% velocidad',
                           'Sin estamina': 'No se puede correr'}
h['estamina']['velocidades'] = {'Caminar': '105 px/s', 'Correr': '180 px/s (198 con botas)'}
h['estamina']['cafe'] = {'Efecto': 'Estamina a 100 al instante',
                         'Bloqueo': 'No se puede usar con la estamina al máximo'}

r = S['radiacion']
r['donde'] = {'Modo': 'Solo supervivencia (barra visible solo aquí)',
              'Zona radiactiva': 'Mapa 850, centro-este (bioma 7)',
              'Partidas viejas 600': 'Sin bioma radiactivo'}
r['como_sube'] = {'Fuente': 'Pisar un charquito radiactivo (fuera de cueva)',
                  'Tiempo pisándolo': 'Más de 3,5 s seguidos',
                  'Subida': 'Fácil +1,2/s · Normal +1,6/s · Difícil +2,2/s',
                  'Tope': '100',
                  'nota': 'Mientras se pisa suena el contador de rads; salir del charco reinicia la cuenta de 3,5 s.'}
for dif, (sube, baja, dano, caja, maletin) in {
        'facil': ('+1,2/s', '12 h de juego', '0,22/s', '16%', '12%'),
        'normal': ('+1,6/s', '18 h de juego', '0,36/s', '11%', '8%'),
        'dificil': ('+2,2/s', '24 h de juego', '0,55/s', '7%', '5%')}.items():
    r['tabla_por_dificultad'][dif] = {
        'Sube': sube, 'Baja sola (tope ≤49)': baja,
        'Daño desde 50': dano, 'Anti-rads en caja fuerte': caja,
        'Anti-rads en maletín': maletin}
r['sintomas'] = {'Radiación >4': 'Tos al azar cada 30-90 s reales',
                 'Radiación >50': 'Partículas y tos extra cada 10-15 s'}
r['dano'] = {'Desde 50': 'Fácil 0,22/s · Normal 0,36/s · Difícil 0,55/s',
             'A 100': 'Daño x2,2', 'nota': 'Daña mientras no baje de 50.'}
r['bajada_sola'] = {'Si el tope fue ≤49': 'Baja sola hasta curarse del todo',
                    'Tiempo': 'Fácil 12 h · Normal 18 h · Difícil 24 h de juego',
                    'Si llegó a ≥50': 'Nunca baja sola'}
r['anti_rads'] = {'Efecto': 'Resta 80 PUNTOS (no un porcentaje)',
                  'Bloqueo': 'No se puede usar con radiación ≤1',
                  'Si queda bajo 50': 'El tope recordado baja a 49: deja de dañar y vuelve a bajar sola',
                  'Dónde sale': 'Contenedores de ruinas (ver tabla por dificultad)'}
r['botiquin'] = {'Salud': 'A 100', 'Radiación y tope': 'A cero',
                 'Con salud al máximo': 'Se puede usar si hay radiación',
                 'Venda': 'Solo +30 de salud, no toca la radiación'}

m = S['mapa']
m['partidas_nuevas'] = {'Tamaño': '850x850 tiles', 'Mapa': 'FIJO en supervivencia y oleadas',
                        'Siempre en el mismo sitio': 'Terreno, silueta forma 4, biomas, lago, ciudad, cuevas, ruinas, zona radiactiva y búnker',
                        'La semilla solo mueve': 'Objetos, recursos, árboles, botín y minas de superficie',
                        'nota': 'Las partidas viejas 600 conservan su mapa y semilla de antes.'}
m['en_850'] = ['Zona radiactiva: centro-este, entre pradera y pantano, con charquitos radiactivos',
               'Cuevas: 16-22 entradas (en 600: 10-16), solo en supervivencia',
               'Ruinas: +2 zonas respecto al mapa 600']
m['partidas_viejas_600'] = {'Isla': '600x600, elipse de costa anterior',
                            'Sin': 'Forma 4 ni Zona radiactiva',
                            'nota': 'El tamaño se guarda en la partida (mapSize) y se respeta al cargar; su isla no se toca.'}

g = S['guardado']
g['ranuras'] = {'Por modo': '10 ranuras', 'Bancos': 'Oleadas y supervivencia independientes, nunca mezclados',
                'En pantalla': '5 a la izquierda y 5 a la derecha'}
g['cargar'] = {'Pestañas': 'OLEADAS y SUPERVIVENCIA (abre en SUPERVIVENCIA)',
               'Cada pestaña': 'Muestra solo sus partidas',
               'Más reciente': 'Marcado con estrella y «MÁS RECIENTE»'}
g['que_se_guarda'] = ['Mundo: semilla y tamaño de mapa',
                      'Progreso: día/oleada, hora, dificultad, personaje y posición',
                      'Estado: salud, estamina, hambre y radiación',
                      'Objetos: inventario, barra rápida, dinero y abatidos',
                      'Base: construcciones (muros/puertas/suelos), antorchas, camas, fogatas, banderas, mesas, hornos y almacenamiento',
                      'Mundo vivo: árboles/fruta/resina, cuevas, minas, cofres y botín de ruinas',
                      'Eventos: meteoritos y estado de eventos aleatorios',
                      'Extra: minimapa explorado y miniatura']

me = S['meteorito']
me['primera_vez'] = {'Cuándo': 'Obligatorio entre el día 5 y el 9',
                     'Hora': 'Diurna, 08:00-16:59',
                     'nota': 'El día se sortea al empezar; si no se dan las condiciones queda pendiente y cae en la primera oportunidad diurna válida.'}
me['segunda_vez'] = {'Desde': 'Día 30', 'Sorteo': 'Diario a las 12:00, 3% exacto'}
me['tercera_vez'] = {'Desde': 'Día 40', 'Sorteo': 'Diario a las 12:00, 0,5%',
                     'Después': 'Nunca más'}
me['condiciones'] = {'Modo': 'Solo supervivencia, nunca en oleadas',
                     'Hora': 'De día, 07:00-18:59',
                     'Sitio': 'Superficie, jugador en jungla o pradera',
                     'Nunca': 'En la base, cerca de búnker/ruinas/edificios ni encima del jugador'}
me['impacto'] = {'Roca': '5-10 tiles, vuela 2 s con estela de fuego',
                 'Queda': 'Cráter y roca impisable en el mundo (se guarda y se carga)',
                 'Zombis cercanos': 'Mueren (radio = radio de la roca + 130 px)',
                 'Jugador': 'La caída directa nunca daña; la onda cercana hace máx. 25 decreciente y nunca baja de 1 de salud'}
me['conteo'] = {'Se guarda': 'Conteo y estado en la partida',
                'Partida nueva': 'Reinicia',
                'Modo DIOS (15)': 'Forzarlo no gasta el conteo'}
me['nota_modo'] = {'nota': 'Exclusivo de supervivencia: en oleadas ni se sortea ni se ejecuta, y tampoco se puede forzar con DIOS 15.'}

# ---------------- OLEADAS ----------------
f = O['inicio_y_flujo']
f['inicio'] = {'Hora': '17:40', 'Arma inicial': 'Pistola (cargador 12, reserva 48) y puño',
               'Primera oleada': '18:00 («PRIMERA OLEADA A LAS 18:00 h»)',
               'Salud y estamina': '100', 'Dinero': '0'}
f['flujo'] = {'Al limpiar la oleada': 'Bono de dinero → pantalla de guardado → tienda',
              'Siguiente oleada': 'Botón de siguiente oleada',
              'Cajas y barriles': 'Se reponen en cada oleada'}
f['tamano'] = {'Fórmula': 'total = redondeo((6 + 4n) x dificultad x densidad), mínimo 1',
               'Oleada 1': '10', 'Oleada 2': '14', 'Oleada 3': '18',
               'Oleada 5': '26 (+1 del jefe)', 'Oleada 10': '46 (+1 del jefe)',
               'nota': 'Ejemplos en NORMAL con densidad por defecto; n = número de oleada.'}
f['densidad'] = {'Ajuste': 'Opciones, 1-50 (defecto 10 = lo anterior)',
                 'Fórmula': 'mult = (densidad/10)^(1+0,12(n-1))',
                 'Efecto': 'La diferencia crece con las oleadas',
                 'nota': 'Solo se aplica a partida nueva.'}
f['aparicion'] = {'Grupos': '8-12 zombis juntos',
                  'Distancia': 'Cerca del jugador (8-15 tiles)',
                  'Cada grupo': 'Cada max(0,35; 0,9-0,05n) s',
                  'Tope vivos': '120 a la vez (baja hasta 40 si los FPS caen, y se recupera)',
                  'El resto': 'Espera en cola'}
f['tipos'] = {'Normal': 'El resto de la tirada (mínimo 3% en oleadas altas)',
              'Corredor': 'min(22+2n, 35)%',
              'Hinchado': 'min(16+1,5n, 28)%',
              'Tanque (desde oleada 3)': 'min(4+2(n-3), 12)%',
              'Escupidor': 'min(3+1,5(n-1), 10)%',
              'Explosivo (desde oleada 2)': 'min(5+1,5(n-2), 12)%',
              'Velocidad': '+2% por oleada, hasta +25%',
              'nota': 'Probabilidad por zombi, sin contar al jefe; n = número de oleada.'}
f['ejemplos_tipos'] = {
    'Oleada 1': 'Normal 55,5% · corredor 24% · hinchado 17,5% · escupidor 3%',
    'Oleada 5': 'Normal 18% · corredor 32% · hinchado 23,5% · tanque 8% · escupidor 9% · explosivo 9,5%',
    'Oleada 10+': 'Normal 3% · corredor 35% · hinchado 28% · tanque 12% · escupidor 10% · explosivo 12%'}

O['jefe']['cada_cuanto'] = {'Cuándo': 'Cada 5 oleadas (5, 10, 15...)',
                            'Cantidad': '1 jefe, además del total normal'}
O['jefe']['datos'] = {'Vida': '900 x multiplicador de dificultad',
                      'Daño de contacto': '35 x dificultad',
                      'Velocidad base': '55-70 (+2%/oleada hasta +25%)',
                      'Dinero al matarlo': '200 + bono de racha',
                      'Ataque': '3-4 bolas naranjas grandes cada 3-6 s, a veces en radial'}

d = O['dinero_y_racha']
d['por_abatir'] = {'Normal': '$10', 'Corredor': '$20', 'Hinchado': '$25',
                   'Explosivo': '$25', 'Escupidor': '$30', 'Tanque': '$45',
                   'Jefe': '$200',
                   'nota': 'Solo en oleadas: en supervivencia matar no da dinero ni racha (el dinero de botín sí existe allí).'}
d['racha'] = {'Cada abatido': '+1 a la racha y reinicia su reloj',
              'Se pierde': 'A los 3 s sin abatir, vuelve a 0',
              'Bono': '+1 $ por cada 5 de racha',
              'Aviso': '«¡RACHA xN!» cada 10; el contador se muestra desde racha 3'}
d['bono_oleada'] = {'Al limpiar la oleada n': '+(25 + 5n) $'}

t = O['tienda']
t['cuando'] = {'Cuándo': 'Entre oleadas, tras la pantalla de guardado',
               'En supervivencia': 'No consta apertura de tienda'}
t['reglas_compra'] = {'Una sola vez': 'Armas, chaleco, linterna y botas (quedan «COMPRADA»)',
                      'Arma comprada': 'Cargador lleno y reserva inicial (escopeta 12, subfusil 60, rifle 16)',
                      'Repetibles': 'Munición, venda, botiquín y café',
                      'nota': 'Sin dinero o sin espacio en el inventario, no se vende.'}
t['mejoras']['aplica_a'] = {'Arma': 'La que llevas en la mano (con puño, la pistola)',
                            'Niveles': '3 por mejora y por arma',
                            'nota': 'Se guardan en la partida.'}
for mej in ('DAÑO', 'CARGADOR', 'RECARGA'):
    if mej in t['mejoras']:
        c = t['mejoras'][mej].pop('costes', [])
        t['mejoras'][mej]['costes'] = ' · '.join(f'Nivel {i+1}: ${x}' for i, x in enumerate(c))

q = O['que_no_hay_verificado']
q['hambre'] = {'Hambre': 'No hay: la barra se oculta y el contador no baja',
               'Fruta': 'Cura salud directamente con su valor principal'}
q['radiacion'] = {'Radiación': 'No hay: la barra se oculta',
                  'nota': 'Aunque la descripción del botiquín de la tienda la mencione.'}
q['construccion'] = {'Construir': 'No se puede',
                     'Exigen supervivencia': 'Muros/puertas, modo construcción y colocar mesa de trabajo'}
q['fabricacion'] = {'Pestaña de fabricación': 'NO está bloqueada por modo en el código revisado',
                    'Bloqueado': 'Construir y colocar',
                    'nota': 'No afirmar «sin fabricación en oleadas» sin probarlo en el juego.'}
q['tienda_en_supervivencia'] = {'Tienda': 'Solo se abre al fin de oleada; no consta en supervivencia'}
q['dinero_por_matar_en_supervivencia'] = {'Dinero y racha por abatir': 'Solo de oleadas'}

O['guardado']['ranuras'] = {'Ranuras': '10 propias del modo oleadas',
                            'Banco': 'Independiente del de supervivencia',
                            'Al guardar': 'Vuelve a la tienda de la siguiente oleada'}
O['guardado']['legado'] = {'Guardado antiguo': 'También se escribe el único antiguo (ultima_oleada_save)',
                           'CONTINUAR': 'Abre las ranuras si hay alguna; si no, carga el guardado antiguo en la tienda'}

# ---------------- MUNDO: biomas ----------------
for b in mundo['biomas']:
    b['peligros'] = [p.replace(': ', ' → ', 1) if len(p) > 60 and ': ' in p else p
                     for p in b.get('peligros', [])]
    b['recursos'] = [x.replace(': ', ' → ', 1) if ': ' in x else x
                     for x in b.get('recursos', [])]
# zona radiactiva: peligros con números en filas
for b in mundo['biomas']:
    if b['nombre'] == 'Zona radiactiva':
        b['peligros'] = [
            'Radiación (solo supervivencia) → pisar un charco más de 3,5 s seguidos la sube hasta 100',
            'Subida → Fácil +1,2/s · Normal +1,6/s · Difícil +2,2/s',
            'Desde 50 → la salud baja poco a poco (más rápido a 100) y ya no baja sola',
            'Cura → anti-rads (-80 puntos) o botiquín (a cero)',
            'Tope ≤49 → baja sola: curarse tarda 12 h Fácil, 18 h Normal, 24 h Difícil de juego',
            'Tos → al azar si la radiación pasa de 4']
    if b['nombre'] == 'Ruinas':
        b['peligros'] = ['Muritos y columnas → bloquean el paso',
                         'Caja fuerte → no se abre sin su clave',
                         'Notas de clave → una dentro de las ruinas y otra escondida en otro bioma alcanzable (pradera, bosque, playa o desierto)',
                         'No hay → fibra, yesca ni arcilla']
        b['recursos'] = ['Costales de cemento → 7 en la zona principal',
                         'Bolsas de ladrillos → 7',
                         'Canecas → 6 (dinero, botiquín, balas, piedra o granada)',
                         'Cajas fuertes → máximo 2, clave de 4 dígitos: arma con su munición, dinero, granadas, curación y a veces dinamita, mechero o anti-rads',
                         'Maletines → 4 (granadas, dinero y curación, sin armas)',
                         'Notas en el suelo → ID y clave de una caja fuerte']

# ---------------- MUNDO: cuevas ----------------
c = mundo['cuevas']
c['resumen'] = {'Modo': 'Solo en supervivencia',
                'Cada cueva': 'Mapa propio, se baja por una escalera en la superficie',
                'Dentro': 'No hay oleadas, solo unos pocos zombis normales separados',
                'Segunda salida': 'Cuevas grandes (tamaño 3+): 60% de probabilidad de otra escalera a la superficie'}
c['cantidad_por_mundo'] = {'Mapa 850': '16-22 cuevas procedurales + la mina garantizada',
                           'Mapa 600': '10-16 cuevas procedurales + la mina garantizada'}
c['cofres'] = {
    'botin': {'Ranuras': '9, con cantidad al azar (a veces vacío; lo normal 2-5 objetos)',
              'Comunes': 'Piedra, carbón, yesca, mena de cobre, antorcha, dinero',
              'Normales': 'Mena de hierro y plata, cristal, picos y hacha de piedra o cobre, munición, dinero',
              'Raros': 'Mena de oro, obsidiana, picos mejores, linterna, revólver, machete, ballesta, fusil de caza, katana, diamante, dinero',
              'Curación': 'Cada cofre la sortea: 70% Fácil, 50% Normal, 25% Difícil (venda o botiquín)',
              'nota': 'Las cuevas grandes y los cofres azules/morados suben la probabilidad del rango raro. Una vez generado, el contenido no se vuelve a llenar.'},
    'cantidad': {'Tamaño 1': '0-2 (45% ninguno)', 'Tamaño 2': '0-2',
                 'Tamaño 3': '0-3', 'Tamaño 4': '0-4', 'Tamaño 5': '0-4',
                 'nota': 'Lejos de las escaleras y separados entre sí al menos 25 tiles.'},
    'claves': {'Cerrados con llave': '80% de los cofres',
               'Llave': 'De cobre, escondida en la misma cueva, lejos de los cofres',
               'Al abrir': 'La llave se gasta'},
    'colores': {'Madera': '50%', 'Verde': '25%', 'Azul': '15%', 'Morado': '10%',
                'nota': 'Azul y morado mejoran un poco el botín.'}}
c['enemigos'] = {'Tipos': 'Solo zombis normales, en puntos separados',
                 'Máximo': '6 + 3 por tamaño de cueva (9 en la pequeña, 21 en la gigante)',
                 'Guardianes': '+2 cerca de minas del grupo B, +3 en las del grupo C',
                 'Al entrar': 'Cada punto tiene 70% de probabilidad de tener zombi',
                 'Reaparición': 'Los muertos vuelven entre 6 horas y unos 3 días de juego después'}
c['grupos_de_minerales'] = {
    'Grupos': '3-5 montoncitos del mismo mineral pegados a paredes',
    'Grupo A (cobre, carbón, hierro)': '62% de las cuevas',
    'Grupo B (plata, acero, oro)': '24% de las cuevas',
    'Grupo C (cristal, obsidiana)': '6% de las cuevas',
    'Sin minas': '8% de las cuevas',
    'Diamante': 'Sin mina propia: sale raro de la de obsidiana',
    'nota': 'Dentro del grupo a veces salen todos los minerales y a veces solo 1 o 2. Cada uno de los 8 minerales está garantizado en al menos una cueva del mundo.'}
c['recoleccion'] = {'Piedra': '4-10 nodos', 'Yesca': '85% de las cuevas, 2-5',
                    'Arena': '60% de las cuevas, 2-5', 'Arcilla': '50% de las cuevas, 1-3',
                    'Antorchas': 'Encendidas en las paredes en el 90% de las cuevas'}
c['mina_garantizada']['descripcion'] = {
    'Escalera': 'En la pradera, a unos 197 tiles de camino al norte de la playa inicial',
    'Distancia': 'Aproximadamente 1 minuto caminando',
    'Garantizado': 'Cobre y plata'}
c['tipos_nota'] = {'Generadores de forma': '15 distintos, repartidos barajados entre las cuevas',
                   'nota': 'El tipo «río» es la forma del trazado: los ríos subterráneos con agua están retirados y desactivados en el código.'}

# ---------------- MUNDO: búnker ----------------
bk = mundo['bunker']
bk['resumen'] = {'Modo': 'Solo en supervivencia',
                 'Exterior': 'Edificio de 11x7 tiles en la pradera, al norte de la escalera de la mina garantizada',
                 'Entrada': 'Puerta doble al sur, con sendero de tierra',
                 'Interior': 'Mapa de 40x28 tiles con luz de emergencia roja',
                 'nota': 'Hace falta linterna para ver bien.'}
bk['enemigos'] = {'Dentro': '5 zombis normales (uno por habitación y uno en el pasillo central)',
                  'Reaparición': 'Los que matas no reaparecen'}
bk['interruptores'] = {'Cantidad': '3 de luz en pared (máquinas, dormitorio y almacén)',
                       'Uso': 'Con E, encienden o apagan la luz de esa habitación',
                       'Sin interruptor': 'Armería (penumbra roja) y pasillo (a oscuras)'}
bk['llave'] = {'Dónde': 'Maletín militar de la armería, junto a dinamita y una granada',
               'Abre': 'Puerta de metal de la cerca del patio norte',
               'Al usarla': 'Se gasta y la puerta queda abierta para siempre'}
bk['tarjeta'] = {'Dónde': 'Esquina suroeste del dormitorio',
                 'Abre': 'Puerta de la armería (el lector pasa de rojo a verde)',
                 'Al usarla': 'No se consume; la puerta queda registrada como abierta'}
bk['pasillos'] = {'Unen': 'Un pasillo horizontal y uno vertical unen las habitaciones',
                  'Luz': 'El pasillo queda a oscuras',
                  'Puertas': 'Las abiertas se pueden volver a cerrar con E si no estás encima'}
bk['salida_secreta'] = {'Trampilla': 'Esquina noreste de la sala de máquinas, camuflada entre la hierba',
                        'Sale a': 'Patio cercado con valla alta de metal, 10 tiles al norte del edificio',
                        'Del patio se sale': 'Por la puerta de la cerca, con la llave de la armería',
                        'nota': 'Si sales por la trampilla sin llave, puedes volver a entrar por la misma trampilla.'}
for hab in bk['habitaciones']:
    desc = hab.pop('descripcion', '')
    partes = [p.strip() for p in desc.split('. ') if p.strip()]
    hab['descripcion'] = partes[0].rstrip('.') if partes else ''
    if len(partes) > 1:
        hab['detalle'] = ' · '.join(p.rstrip('.') for p in partes[1:])

# ---------------- MUNDO: enemigos y jefe ----------------
for e in mundo['enemigos']:
    d = e.get('danio', '')
    if ';' in d:
        e['danio'] = [p.strip() for p in d.split(';')]
j = mundo['jefe']
j['cuando'] = {'Modo': 'Solo en oleadas (en supervivencia no sale)',
               'Cuándo': 'Al empezar cada oleada múltiplo de 5 (5, 10, 15...)',
               'Cantidad': '1, sumado al total de la oleada, con el aviso «¡JEFE!»'}
j['ataques'] = [
    'Contacto → 35 de daño por golpe (cada 0,6 s)',
    'Desmembrar → 15% de probabilidad por golpe, fuera del modo DIOS',
    'Salva de fuego → cada 3-6 s, 3 o 4 bolas naranjas grandes a 240 px/s',
    'Formas de la salva → en círculo en todas direcciones o en abanico hacia el jugador',
    'Daño de cada bola → 20 al jugador, 40 a otros zombis, 34 a muros',
    'Ardiendo → no lanza bolas',
    'Daño a muros → multiplicador 2,2, el mayor de todos (en supervivencia no existe)']
j['notas'] = {'Variantes visuales': '3', 'Al matarlo': '$200 en oleadas',
              'Cadáver': 'No deja si explota'}
j['velocidad'] = '55-70 px/s (+2% por oleada, máximo +25%)'

# ---------------- OBJETOS: nota de respawn en filas ----------------
if obj.get('respawn'):
    obj['respawn']['nota_filas'] = [
        'El tiempo se fija → al recoger, agotar o talar, con la dificultad de ese momento',
        'Minas → solo vuelven si el jugador está a más de 320 px',
        'Montoncitos de superficie → solo vuelven si el jugador está a 460 px o más',
        'Árboles → solo vuelven si el jugador está a más de 900 px']

save('modos.json', modos); save('mundo.json', mundo); save('objetos.json', obj)
print('datos reordenados en filas etiqueta -> valor')

# descripciones de biomas en filas (segunda pasada, idempotente si ya es dict)
mundo = load('mundo.json')
DESC = {
 'Pradera': {'Aspecto': 'Hierba verde clara y abierta, flores, arbustos y árboles frondosos (roble y álamo) sin bloquear el paso',
             'Aquí están': 'Ruinas de piedra pequeñas, la mina garantizada de cobre y plata y, normalmente, el búnker militar',
             'nota': 'Es el bioma de fondo de la isla.'},
 'Desierto': {'Dónde': 'Noroeste de la isla', 'Aspecto': 'Arena dorada con dunas, cactus saguaro separados, unos pocos mezquites y rocas',
              'Recolectar': 'El más pobre: sin frutales, fibra ni mármol; la piedra escasea'},
 'Jungla': {'Aspecto': 'El más denso y oscuro: palmeras, ceiba y caoba, plataneras y bambú',
            'Río': 'De aquí nace el río con cascada que cruza hacia la costa oeste',
            'Fruta': 'Los frutales sueltan más: 4-5 en vez de 3-4'},
 'Bosque': {'Dónde': 'Dos masas: norte y centro-sur',
            'Aspecto': 'Roble, pino y abedul separados, huecos caminables amplios, hierba profunda y hojarasca',
            'nota': 'La antigua zona de la ciudad es hoy bosque norte.'},
 'Pantano': {'Dónde': 'Al este', 'Aspecto': 'Suelo oscuro verdoso-morado con pozas de agua morada que no se pueden pisar',
             'Árboles': 'Cipreses y sauces en tierra; jacarandás de copa morada solo aquí',
             'Manglares': 'Solo en el agua somera de las pozas (máx. 2 por poza, 12 por mundo)'},
 'Ruinas': {'Dónde': 'Al sur, entre la pradera y la playa (en el mapa 850, dos zonas extra)',
            'Aspecto': 'Tierra, escombros, fragmentos de pared, columnas, alguna estatua y árboles secos',
            'Botín': 'Se recoge con E y no vuelve a aparecer'},
 'Zona radiactiva': {'Dónde': 'Centro-este, entre pradera y pantano (solo mapas de más de 600 tiles)',
                     'Aspecto': 'Grava y tierra seca, charcos radiactivos pisables con neblina amarillenta, árboles secos y rocas con grietas',
                     'Botín': 'Escaso pero bueno'},
 'Playa': {'Aspecto': 'Banda de arena que rodea la isla, de ancho variable',
           'Inicio': 'En supervivencia siempre se empieza en la playa sur',
           'Puntos de interés': 'Palmeras, un faro en la costa y un naufragio de 3 cascos con cajas del tesoro',
           'nota': 'Cangrejos decorativos que no hacen daño.'},
}
for b in mundo['biomas']:
    if b['nombre'] in DESC and isinstance(b.get('descripcion'), str):
        b['descripcion'] = DESC[b['nombre']]
save('mundo.json', mundo)
print('descripciones de biomas en filas')
