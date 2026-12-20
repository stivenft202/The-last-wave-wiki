#!/usr/bin/env python3
# Genera la wiki de Última Oleada desde data/*.json (extraídos del código vivo).
# Dani la actualiza con cada update: re-extraer datos y correr este script.
import json, html, os, datetime, re
BASE = os.path.expanduser('~/workspace/ultima-oleada-wiki')
def load(n):
    p = os.path.join(BASE, 'data', n)
    return json.load(open(p)) if os.path.exists(p) else {}
obj, mundo, modos = load('objetos.json'), load('mundo.json'), load('modos.json')
E = lambda s: html.escape(str(s)) if s is not None else ''
items = {i['id']: i for i in obj.get('items', [])}
def icon(iid, cls='ic'):
    p = os.path.join(BASE, 'iconos', f'{iid}.webp')
    return f'<img class="{cls}" src="iconos/{iid}.webp" alt="" >' if os.path.exists(p) else f'<span class="{cls} noic">?</span>'
def tit(s):
    return ' '.join(w if w.lower() in ('de','la','el','y','en') and i else w.capitalize() for i,w in enumerate(str(s).lower().split()))
def nombre(iid):
    i = items.get(iid); return tit(i["nombre"]) if i else iid
def receta_html(i):
    if not i.get('receta'): return '<span class="sin">Sin receta</span>'
    parts = [f'{icon(r["id"],"ic-s")} {E(nombre(r["id"]))} ×{r["cantidad"]}' for r in i['receta']]
    sal = f' → ×{i["salida"]}' if i.get('salida') and i['salida'] != 1 else ''
    return ' + '.join(parts) + sal

# ---------- render genérico para mundo/modos ----------
def pretty_key(k):
    t=str(k).replace('_',' ').strip().capitalize()
    return {'Aparicion':'Aparición','Danio':'Daño','Dano':'Daño','Facil':'Fácil','Dificil':'Difícil','Dia':'Día','Descripcion':'Descripción','Municion':'Munición','Radiacion':'Radiación','Bunker':'Búnker','Numero':'Número','Tamano':'Tamaño','Tamanos':'Tamaños','FACIL':'Fácil','NORMAL':'Normal','DIFICIL':'Difícil','Nota':'Nota','Que se guarda':'Qué se guarda','Como sube':'Cómo sube','Donde':'Dónde','Cuando':'Cuándo','Cada cuanto':'Cada cuánto','Por abatir':'Por abatir','Dias 1 2':'Días 1-2','Dias 3 5':'Días 3-5','Dia 6 en adelante':'Día 6 en adelante','Dia 1':'Día 1','Anti rads':'Anti-rads','Botiquin':'Botiquín','Cafe':'Café','Tamano oleada solo oleadas':'Tamaño oleada (solo oleadas)','Cantidad total y tope simultaneo':'Cantidad total y tope simultáneo','Especiales por dia':'Especiales por día','Dia de respiro':'Día de respiro','Nota noche':'Nota','Objetos iniciales por dificultad':'Objetos iniciales','Diferencias en supervivencia':'Diferencias','Multiplicadores zombi':'Multiplicadores del zombi','Pesos especiales':'Pesos de aparición','Tabla por dificultad':'Por dificultad','Bajada sola':'Bajada sola','Partidas nuevas':'Partidas nuevas','Partidas viejas 600':'Partidas viejas (600)','En 850':'En el mapa 850','Primera vez':'Primera vez','Segunda vez':'Segunda vez','Tercera vez':'Tercera vez','Nota modo':'Nota','Inicio y flujo':'Inicio y flujo','Ejemplos tipos':'Ejemplos por oleada','Dinero y racha':'Dinero y racha','Bono oleada':'Bono por oleada','Reglas compra':'Reglas de compra','Aplica a':'Aplica a','Que no hay verificado':'Qué no hay (verificado)','Dinero por matar en supervivencia':'Dinero por matar en supervivencia','Tienda en supervivencia':'Tienda en supervivencia','Hambre salud estamina':'Hambre, salud y estamina','Efecto hambre baja':'Hambre baja','Comer fruta':'Comer fruta','Dano zombi':'Daño de zombi','Cantidad por mundo':'Cantidad por mundo','Grupos de minerales':'Grupos de minerales','Mina garantizada':'Mina garantizada','Minerales por pico':'Minerales por pico','Temas mini bioma':'Temas (mini-bioma)','Tipos nota':'Nota','Comportamiento especial':'Comportamiento','Dinero oleadas':'Dinero en oleadas','Ciclos de picado por montoncito':'Picadas por montoncito','Pico minimo':'Pico mínimo','Peso aproximado':'Peso aproximado','Salida secreta':'Salida secreta','Oleada 10 mas':'Oleada 10+','Normal minimo':'Normal mínimo','Velocidad maxima':'Velocidad máxima','Cada cuanto':'Cada cuánto','Hordas que aprenden':'Hordas que aprenden','Que anota':'Qué anota','Sorteos de cada noche':'Sorteos de cada noche','Cocina':'Cocina','La cocina':'La cocina','Hongos y veneno':'Hongos y veneno','Reloj y mapa':'Reloj circular y botón mapa','Reloj circular':'Reloj circular','Boton mapa':'Botón mapa','Contenedores':'Contenedores','Caja y cofre tuyos':'Caja y cofre tuyos','Del mundo':'Contenedores del mundo','Dinero':'Dinero (solo en oleadas)','Dinero solo en oleadas':'Dinero (solo en oleadas)','Donde aparece':'Dónde aparece','Vida por dificultad':'Vida (Fácil / Normal / Difícil)','Dano por dificultad':'Daño (Fácil / Normal / Difícil)','Botin':'Botín','Reaparicion':'Reaparición','Creador de personaje':'Creador de personaje','Inventario dios':'Inventario DIOS infinito','Base y antorchas':'Base y antorchas','Explosiones y caida':'Explosiones y caída','Aspectos nuevos':'Aspectos nuevos','Cabezas':'Cabezas estandarizadas','Cadaveres':'Cadáveres','Aspectos':'Aspectos','Dinero oleadas':'Dinero en oleadas'}.get(t,t)
def kv_row(k, val):
    if isinstance(val, list):
        val = ' · '.join(str(x) for x in val)
    # etiqueta o valor largos: apilados (etiqueta arriba, valor debajo a todo
    # el ancho de la tarjeta) para que nada se parta letra por letra ni se salga
    larga = ' larga' if len(str(pretty_key(k))) > 26 or len(str(val)) > 90 else ''
    return f'<div class="kv{larga}"><span>{E(pretty_key(k))}</span><b>{E(val)}</b></div>'
def nota_html(txt):
    return f'<p class="nota">{E(txt)}</p>'
def uso_html(txt):
    # uso con segmentos separados por · o <br>: cada segmento en su fila
    partes = [p.strip() for p in re.split(r'·|<br\s*/?>', str(txt)) if p.strip()]
    if len(partes) <= 1: return f'<p class="uso">{E(txt)}</p>'
    return '<ul class="uso-lista">' + ''.join(f'<li>{E(p)}</li>' for p in partes) + '</ul>'
def tarjeta(titulo, body):
    t = f'<h4>{E(titulo)}</h4>' if titulo else ''
    # tarjeta con mucho texto corrido: a ancho completo para que no se haga altísima
    ancho = ' ancho' if len(re.sub(r'<[^>]+>','',body)) > 900 else ''
    return f'<article class="bloque{ancho}">{t}{body}</article>'
def render_inner(v):
    # contenido dentro de una tarjeta .bloque: filas clave-valor y sublistas
    if isinstance(v, dict):
        out=[]
        for k,val in v.items():
            if k in ('fuente','meta') or val in (None,'',[],{}): continue
            if k == 'nota':
                out.append(nota_html(val))
            elif isinstance(val, dict):
                out.append(f'<h4 class="sub">{E(pretty_key(k))}</h4>' + render_inner(val))
            elif isinstance(val, list) and val:
                # lista de datos: subtítulo y cada dato en su fila, no unidos con ·
                out.append(f'<h4 class="sub">{E(pretty_key(k))}</h4>' + render_inner(val))
            else:
                out.append(kv_row(k, val))
        return ''.join(out)
    if isinstance(v, list):
        if all(isinstance(x,(str,int,float)) for x in v):
            filas=[]
            for x in v:
                m = re.match(r'^([^:→]{2,42})\s*(?:→|:)\s*(.+)$', str(x))
                filas.append(kv_row(m.group(1), m.group(2)) if m else f'<div class="kv solo"><b>{E(x)}</b></div>')
            return ''.join(filas)
        out=[]
        for x in v:
            if isinstance(x, dict):
                titulo = x.get('nombre') or x.get('tipo') or x.get('titulo') or ''
                resto = {k:val for k,val in x.items() if k not in ('nombre','tipo','titulo','id','fuente')}
                if titulo: out.append(f'<h4 class="sub">{E(str(titulo))}</h4>')
                out.append(render_inner(resto))
            else:
                out.append(render_inner(x))
        return ''.join(out)
    return f'<p>{E(v)}</p>'
def render_section(v):
    # una sección: sus hijos van como tarjetas en rejilla .tablas (2-3 por fila);
    # las listas largas de fichas quedan como rejilla .grid a ancho completo
    if isinstance(v, dict):
        segmentos, bloques, filas = [], [], []
        def flush_filas():
            if filas: bloques.append(tarjeta('', ''.join(filas))); filas.clear()
        def flush_bloques():
            flush_filas()
            if bloques: segmentos.append('<div class="tablas">' + ''.join(bloques) + '</div>'); bloques.clear()
        for k,val in v.items():
            if k in ('fuente','meta') or val in (None,'',[],{}): continue
            if isinstance(val, list) and len(val) >= 4 and all(isinstance(x,dict) for x in val):
                flush_bloques()
                segmentos.append(f'<h4>{E(pretty_key(k))}</h4>' + render(val,1))
            elif isinstance(val,(dict,list)):
                flush_filas()
                bloques.append(tarjeta(pretty_key(k), render_inner(val)))
            elif len(str(val)) > 120:
                # dato de texto largo: su propia tarjeta angosta, no fila de tabla ancha
                flush_filas()
                bloques.append(tarjeta(pretty_key(k), nota_html(val)))
            else:
                filas.append(kv_row(k, val))
        flush_bloques()
        return ''.join(segmentos)
    if isinstance(v, list):
        return render(v,1)
    return '<div class="tablas">' + tarjeta('', f'<p>{E(v)}</p>') + '</div>'
def render(v, depth=0):
    if v is None: return ''
    if isinstance(v, (str,int,float,bool)): return f'<p>{E(v)}</p>' if depth==0 else E(v)
    if isinstance(v, list):
        if not v: return ''
        if all(isinstance(x,(str,int,float)) for x in v):
            return '<ul>' + ''.join(f'<li>{E(x)}</li>' for x in v) + '</ul>'
        if all(isinstance(x,dict) for x in v):
            out=[]
            for x in v:
                titulo = x.get('nombre') or x.get('tipo') or x.get('titulo') or ''
                iid = x.get('id') or ''
                resto = {k:val for k,val in x.items() if k not in ('nombre','tipo','titulo','id','fuente')}
                partes=[]
                for k,val in resto.items():
                    if val in (None,'',[],{}): continue
                    if k in ('descripcion','nota') and isinstance(val,str):
                        partes.append(nota_html(val))
                    elif k == 'descripcion':
                        partes.append(render_inner(val))
                    elif isinstance(val,(dict,list)):
                        partes.append(f'<h4 class="sub">{E(pretty_key(k))}</h4>' + render_inner(val))
                    else:
                        partes.append(kv_row(k,val))
                body = ''.join(partes)
                out.append(f'<article class="card">{icon(iid) if iid else ""}<h4>{E(str(titulo))}</h4>{body}</article>')
            return '<div class="grid">' + ''.join(out) + '</div>'
        return ''.join(render(x,depth+1) for x in v)
    if isinstance(v, dict):
        if depth == 0:
            # si los hijos son secciones (dicts), cada una con su título y su rejilla;
            # si es una ficha suelta (p. ej. el jefe), va directa en rejilla de tarjetas
            hijos = [val for k,val in v.items() if k not in ('fuente','meta') and val not in (None,'',[],{})]
            if hijos and all(isinstance(val, dict) for val in hijos):
                return ''.join(f'<h3>{E(pretty_key(k))}</h3>' + render_section(val)
                               for k,val in v.items() if k not in ('fuente','meta') and val not in (None,'',[],{}))
            return render_section(v)
        return render_inner(v)
    return E(v)

# ---------- objetos ----------
grupos_donde = [('fabricación normal','Fabricación normal'),('mesa de trabajo','Mesa de trabajo básica'),
                 ('horno','Horno de piedra'),('cocina','Platos de cocina'),('tienda oleadas','Tienda de oleadas'),('sin receta','Sin receta: se encuentra o se compra')]
sec_rec = '<p>Todo lo que se puede fabricar, con su icono, su receta y su descripción del juego. Spoilers abiertos.</p>'
sec_obj = '<p>Objetos que no se fabrican: se encuentran en el mundo o se compran en la tienda de oleadas, con su descripción tal cual sale en el juego. Spoilers abiertos.</p>'
sec_cocina_platos = ''
for clave,titulo in grupos_donde:
    lista=[i for i in obj.get('items',[]) if i.get('donde')==clave]
    if not lista: continue
    bloque = f'<h3>{titulo} ({len(lista)})</h3><div class="grid">'
    for i in lista:
        nota=f'<p class="nota">{E(i["nota"])}</p>' if i.get('nota') else ''
        precio=f'<div class="kv"><span>Precio oleadas</span><b>${i["precioOleadas"]}</b></div>' if i.get('precioOleadas') else ''
        bloque += (f'<article class="card" id="obj-{i["id"]}">{icon(i["id"])}<h4>{E(tit(i["nombre"]))}</h4>'
                    f'{uso_html(i["uso"])}<div class="kv"><span>Receta</span><b>{receta_html(i)}</b></div>{precio}{nota}</article>')
    bloque += '</div>'
    if clave in ('fabricación normal','mesa de trabajo','horno'): sec_rec += bloque
    elif clave == 'cocina': sec_cocina_platos = bloque
    else: sec_obj += bloque
# horno + respawn (van en Recetas)
if obj.get('horno'):
    sec_rec += '<h3>Fundición en el horno de piedra</h3><div class="grid">'
    for h in obj['horno']:
        sec_rec += (f'<article class="card">{icon(h.get("salida",""))}<h4>{E(tit(h.get("salidaNombre","")))}</h4>'
            f'<div class="kv"><span>Entrada</span><b>{icon(h.get("entrada",""),"ic-s")} {E(tit(h.get("entradaNombre","")))} ×{h.get("cantidad","")}</b></div>'
            f'<div class="kv"><span>Carbón</span><b>{icon("carbon","ic-s")} ×{h.get("carbon","")}</b></div>'
            f'<div class="kv"><span>Tiempo</span><b>{h.get("segundos","")} s</b></div>'
            f'<div class="kv"><span>Sale</span><b>×{h.get("salidaCantidad",1)}</b></div></article>')
    sec_rec += '</div>'
r = obj.get('respawn',{})
if r.get('grupos'):
    sec_rec += f'<h3>Tiempos de reaparición (respawn)</h3><div class="tablas">' + tarjeta('Nota', render_inner(r.get('nota_filas') or [r.get('nota','')]))
    for g,filas in r['grupos'].items():
        sec_rec += f'<article class="bloque"><h4>{E(pretty_key(g))}</h4><table><tr><th>Recurso</th><th>Fácil</th><th>Normal</th><th>Difícil</th></tr>'
        for f in filas:
            def t(x): return E(x.get('texto') if isinstance(x,dict) else x)
            sec_rec += f'<tr><td>{E(str(f.get("nombre","")))}</td><td>{t(f.get("facil"))}</td><td>{t(f.get("normal"))}</td><td>{t(f.get("dificil"))}</td></tr>'
        sec_rec += '</table></article>'
    sec_rec += '</div>'


# cocina: tabla compacta en Recetas + página propia con fuentes y hongos
if obj.get('cocina'):
    filas = ''
    for r in obj['cocina']['recetas']:
        it = items[r['out']]
        req = ' + '.join(f'{icon(k,"ic-s")} {E(nombre(k))} ×{v}' for k,v in r['req'].items())
        filas += f'<div class="kv larga"><span>{icon(r["out"],"ic-s")} {E(tit(it["nombre"]))} · {E(it["uso"])}</span><b>{req}</b></div>'
    sec_rec += '<h3>Cocina: los 20 platos</h3><div class="tablas">' + tarjeta('Receta de cada plato (detalle e ingredientes en la página Cocina)', filas) + '</div>'
    fuentes_cards = [
      ('cajaComida','Caja de comida','En ruinas y jungla. Con E salen 2-3 verduras al azar: lechuga, tomate o zanahoria. Vuelve en 2 días (2880 min de juego).'),
      ('cajaPescados','Caja de pescados','En la playa, junto al mar. Con E salen 2-3 pescados mezclados, de mar y de agua dulce. Vuelve en 2 días (2880).'),
      ('cangrejoVivo','Cangrejo vivo','Camina por la playa y el desierto, y rodea las cajas. Tiene 40 de vida y si te pega quita 3 de salud cada 1,4 s. Al matarlo suelta el cangrejo para cocinar y reaparece en 1 día (1440), lejos de ti.'),
      ('cangrejoMuerto','Cangrejo muerto','Patas arriba en la arena: con E recoges 1 cangrejo. Vuelve en 1 día (1440).'),
      ('panal','Panal en árbol','En bosque y jungla. Sacudiendo el árbol 3-5 veces caen 1-2 mieles. Vuelve en 2 días (2880).'),
      ('nidoArbol','Nido en árbol','En pradera, bosque y jungla. Al sacudirlo 3-5 veces el nido cae al suelo. Vuelve en 2 días (2880).'),
      ('nidoSueloHuevos','Nido en el suelo','El nido caído trae 2-3 huevos (a veces viene vacío): se recogen con E.'),
      ('arbustoBaya','Arbusto de bayas','En el bosque: con E da 2-3 bayas del bosque. Vuelve en 1 día (1440).'),
      ('frutosCactus','Frutos en el cactus','En el desierto: sacudiendo el cactus 2-3 veces caen 2 frutos. Vuelven en 1 día (1440).'),
      ('coco','Coco','De las palmeras, sacudiéndolas. Vuelve en 1 día (1440; en Fácil, 2 días). Se come crudo (hambre +14) y es ingrediente.'),
    ]
    sec_cocina = ('<p>La cocina es una estación colocable de 2x1, solo en supervivencia. Se fabrica en la mesa de trabajo básica con barra de acero ×10, barra de hierro ×8 y tablones ×6. '
      'Con E junto a ella se abre su ventana: eliges plato y cantidad, cocinar es instantáneo y el plato queda en la ranura de salida para recogerlo.</p>'
      + sec_cocina_platos
      + '<h3>Ingredientes y dónde salen</h3><div class="grid">'
      + ''.join(f'<article class="card">{icon(iid)}<h4>{E(tit)}</h4>{uso_html(txt)}</article>' for iid,tit,txt in fuentes_cards)
      + '</div><div class="tablas">'
      + tarjeta('El resto de ingredientes', render_inner([
          'Huerto → lechuga, tomate y zanahoria se cosechan con E y rebrotan al día siguiente',
          'Jungla → brote de bambú y carne de ave silvestre (también en pradera y bosque)',
          'Fruta → plátano de las plataneras y coco de las palmeras, sacudiendo el árbol',
          'Crudos → frutas y verduras se comen crudas; huevo, pescado, cangrejo y ave piden cocina']))
      + tarjeta('Hongos y veneno', render_inner([
          'Tipos → 5 hongos en pantano y jungla: silvestre, de tronco, azul de sombra, coral y de velo gris',
          'Recoger → con E, 1 por hongo (el grande da 2); vuelven en 1 día (1440 min de juego)',
          'Ojo → uno de los cinco envenena al comerlo crudo. Cuál es, es sorpresa para el jugador: aquí no se revela',
          'Veneno → quita 1 de salud por segundo: 3 en Fácil, 6 en Normal y 12 en Difícil, con burbujas moradas y la barra de salud parpadeando',
          'Cura del veneno → solo el botiquín grande y el antídoto (tarrito con cruz médica, en caja fuerte y maletín); la venda no lo cura',
          'Cocinar → las recetas con hongos usan el hongo silvestre']))
      + tarjeta('Tiempos de reaparición', render_inner([
          '1440 min de juego (1 día) → arbusto de bayas, hongos, ave, brote de bambú, fruto de cactus, cangrejo vivo y muerto, huerto',
          '2880 min de juego (2 días) → caja de comida, caja de pescados, panal y nido']))
      + '</div>')
else:
    sec_cocina = '<p>En construcción.</p>'
# contenedores en Objetos
sec_obj += ('<h3>Contenedores</h3><div class="grid">'
  + f'<article class="card">{icon("caja")}<h4>Caja tuya</h4>' + render_inner({'Ranuras':'3x3 (9)','Receta':'Tablones ×5','Uso':'Se coloca en la base y se abre con E'}) + '</article>'
  + f'<article class="card">{icon("cofre")}<h4>Cofre tuyo</h4>' + render_inner({'Ranuras':'4x4 (16)','Receta':'Barra de cobre ×5 + tablones ×3','Uso':'Se coloca en la base y se abre con E'}) + '</article>'
  + f'<article class="card">{icon("cajaComida")}<h4>Caja de comida</h4>' + render_inner({'Dónde':'Ruinas y jungla','Da':'2-3 verduras al azar','Vuelve':'2 días (2880 min de juego)'}) + '</article>'
  + f'<article class="card">{icon("cajaPescados")}<h4>Caja de pescados</h4>' + render_inner({'Dónde':'Playa, junto al mar','Da':'2-3 pescados de mar y de agua dulce','Vuelve':'2 días (2880 min de juego)'}) + '</article>'
  + '</div><div class="tablas">'
  + tarjeta('Cómo se usan los tuyos', render_inner([
      'Abrir → con E se abre el contenedor más cercano','Mover objetos → arrastrar pilas entre inventario y contenedor',
      'Dividir → clic derecho en una pila de 2 o más','Pasar todo → doble clic pasa la pila entera al otro lado',
      'Nombre y color → nombre editable y 10 colores en la misma ventana',
      'Recogerlo → clic derecho: mover, o agregarlo al inventario si está vacío',
      'Guardado → contenido, nombre y color se guardan en la partida']))
  + tarjeta('Contenedores del mundo', render_inner([
      'Cofre de cueva → 9 ranuras con botín al azar; el 80% pide llave de cobre y no se vuelve a llenar',
      'Caja fuerte de ruinas → clave de 4 dígitos de la nota del suelo: arma con su munición, granadas y curación',
      'Maletín de ruinas → granadas y curación, sin armas',
      'Caja y maletín militares → en el búnker, con botín fijo',
      'Caneca de basura → contenedor como el maletín, con ventanita propia y varios objetos dentro (2-4 pilas en ruinas, 3-5 en ciudad); no desaparece al revisarla ni al vaciarla',
      'Cajas de madera destruibles → en ruinas, playa, cuevas y mazmorras: se rompen a golpes (5 puños, menos con armas blancas según su daño, 1 bala) y sueltan botín al azar; el 35% vienen vacías',
      'Dinero → solo en oleadas: en supervivencia ningún contenedor trae dinero',
      'Se quedan → caja fuerte y maletín persisten y se reabren aunque estén vacíos']))
  + '</div>')

# ---------- armas ----------
sec_arm = '<h3>Armas de fuego</h3><div class="grid">'
for a in obj.get('armas',[]):
    mun=a.get('municion') or {}
    sec_arm += (f'<article class="card">{icon(a["id"])}<h4>{E(tit(a["nombre"]))}</h4>'
      f'<div class="kv"><span>Daño</span><b>{a["danio"]}</b></div><div class="kv"><span>Cargador</span><b>{a["cargador"]}</b></div>'
      f'<div class="kv"><span>Manos</span><b>{a["manos"]}</b></div>'
      f'<div class="kv"><span>Munición</span><b>{icon(mun.get("id",""),"ic-s")} {E(str(mun.get("nombre","")))}</b></div>'
      + (f'<div class="kv"><span>Especial</span><b>{E(a["especial"])}</b></div>' if a.get('especial') else '')
      + (f'<div class="kv"><span>Precio oleadas</span><b>${a["precioOleadas"]}</b></div>' if a.get('precioOleadas') else '')
      + f'<div class="kv"><span>Recarga</span><b>{a.get("segundosRecarga","")} s</b></div></article>')
sec_arm += '</div><h3>Cuerpo a cuerpo y herramientas de golpe</h3><div class="grid">'
for a in obj.get('cuerpoACuerpo',[]):
    sec_arm += (f'<article class="card">{icon(a["id"])}<h4>{E(str(a.get("nombre","")))}</h4>'
      f'<div class="kv"><span>Daño</span><b>{a.get("danio","")}</b></div>'
      f'<div class="kv"><span>Manos</span><b>{a.get("manos","")}</b></div>{uso_html(a.get("uso",""))}</article>')
sec_arm += '</div>'

sup = modos.get('supervivencia',{}); ole = modos.get('oleadas',{})
sec_sup = render(sup) if sup else '<p>En construcción.</p>'
tienda=''
if obj.get('tiendaOleadas'):
    tienda='<h3>Tienda entre oleadas</h3><div class="grid">' + ''.join(
      f'<article class="card">{icon(t["id"])}<h4>{E(str(t.get("nombre","")))}</h4>{uso_html(t.get("descripcion",""))}<div class="kv"><span>Precio</span><b>${t.get("precio","")}</b></div></article>'
      for t in obj['tiendaOleadas']) + '</div>'
sec_ole = (render(ole) if ole else '') + tienda
# biomas: imagencita IA cenital por bioma (iconos/bioma-*.webp)
BIOMA_IMG = {'Pradera':'pradera','Desierto':'desierto','Jungla':'jungla','Bosque':'bosque',
             'Pantano':'pantano','Ruinas':'ruinas','Zona radiactiva':'radiactiva','Playa':'playa'}
sec_bio = '<div class="grid">' + ''.join(
    f'<article class="card"><img class="bioma-img" src="iconos/bioma-{BIOMA_IMG.get(b["nombre"],"pradera")}.webp" alt="{E(b["nombre"])}">'
    f'<h4>{E(b["nombre"])}</h4>'
    + render_inner({k:v for k,v in b.items() if k not in ('nombre','id','fuente')})
    + '</article>'
    for b in mundo.get('biomas',[])) + '</div>'
# enemigos: sprite cenital del propio juego por tipo (iconos/zombi-*.webp)
ZOMBI_IMG = {'Zombi normal':'normal','Corredor':'corredor','Hinchado':'hinchado','Tanque':'tanque',
             'Escupidor':'escupidor','Explosivo':'explosivo','Jefe':'jefe'}
enem = mundo.get('enemigos',[]); jefe = mundo.get('jefe',{})
sec_ene = ('<p>Aspectos nuevos por tipo, cabezas del mismo tamaño estándar y cadáver completo al morir. El dinero por abatir es solo en oleadas.</p><h3>Zombis</h3><div class="grid">') + ''.join(
    f'<article class="card"><img class="zombi-img" src="iconos/zombi-{ZOMBI_IMG.get(e["nombre"],"normal")}.webp" alt="{E(e["nombre"])}">'
    f'<h4>{E(e["nombre"])}</h4>'
    + render_inner({k:v for k,v in e.items() if k not in ('nombre','tipo','fuente')})
    + '</article>'
    for e in enem) + '</div>'
# animales: imagen real del juego por especie (iconos/animal-*.webp)
anim = mundo.get('animales',[])
if anim:
    sec_ene += ('<h3>Animales</h3><p>Animales de bioma y cueva: viven en nidos repartidos por la semilla '
      'del mapa, salen solos todo el día y solo atacan si te acercas o los hieres. Al matarlos quedan '
      'muertos hasta el día siguiente. El veneno quita 1 de vida por segundo durante el total indicado; '
      'lo curan el antídoto y el botiquín grande. Vida y daño van en orden Fácil / Normal / Difícil.</p>'
      '<div class="grid">') + ''.join(
      f'<article class="card"><img class="zombi-img" src="iconos/{a["id"]}.webp" alt="{E(a["nombre"])}">'
      f'<h4>{E(a["nombre"])}</h4>'
      + render_inner({k:v for k,v in a.items() if k not in ('nombre','id','fuente')})
      + '</article>'
      for a in anim) + '</div>'
sec_ene += ('<h3>El jefe</h3>'+render(jefe) if jefe else '') + ('<h3>Aspectos, cabezas y cadáveres</h3>'+render(mundo.get('enemigos_extra',{})) if mundo.get('enemigos_extra') else '')
sec_cue = '<h3>Cuevas</h3>'+render(mundo.get('cuevas',{}))+'<h3>Búnker</h3>'+render(mundo.get('bunker',{}))

# ---------- subpáginas ----------
# (archivo, título menú, título página, icono del botón, contenido)
PAGINAS = [
 ('supervivencia.html','Supervivencia','Modo Supervivencia','fogata',sec_sup),
 ('oleadas.html','Oleadas','Modo Oleadas','horda',sec_ole),
 ('recetas.html','Recetas','Recetas y fabricación','mesaTrabajo',sec_rec),
 ('cocina.html','Cocina','Cocina e ingredientes','cocina',sec_cocina),
 ('objetos.html','Objetos','Objetos','cofre',sec_obj),
 ('armas.html','Armas','Armas','esc',sec_arm),
 ('biomas.html','Biomas','Biomas','arbol',sec_bio),
 ('enemigos.html','Enemigos','Enemigos, animales y jefe','zombi',sec_ene),
 ('cuevas.html','Cuevas y búnker','Cuevas y búnker','picoHierro',sec_cue),
]
fecha = datetime.date.today().isoformat()
CSS = """
@font-face{font-family:'Press Start 2P';src:url('press-start-2p.ttf')}
@font-face{font-family:Oswald;src:url('oswald-sub.ttf')}
*{box-sizing:border-box}body{margin:0;background:#2b1d12;color:#3a2415;font-family:Oswald,system-ui,sans-serif;font-size:18px;line-height:1.45}
header{background:linear-gradient(#4a2f1a,#2b1d12);color:#efe0bd;text-align:center;padding:28px 16px 18px;border-bottom:4px solid #c9a227}
header h1{font-family:'Press Start 2P',monospace;font-size:clamp(18px,4vw,34px);margin:0 0 8px;color:#efe0bd;text-shadow:3px 3px 0 #000}
header h1 a{color:inherit;text-decoration:none}
header p{margin:0;color:#d9c08a}
nav{position:sticky;top:0;z-index:9;background:#3a2415;display:flex;flex-wrap:wrap;gap:6px;justify-content:center;padding:10px}
nav a{color:#efe0bd;text-decoration:none;font-family:'Press Start 2P',monospace;font-size:11px;padding:9px 12px;border:2px solid #c9a227;border-radius:8px;background:#54341d}
nav a:hover,nav a.activo{background:#c9a227;color:#2b1d12}
main{max-width:1180px;margin:0 auto;padding:18px 14px 60px}
.sec,.portada{background:linear-gradient(#f3e5c3,#e8d5a8);border:3px solid #8a5a2b;border-radius:14px;padding:22px;margin:22px 0;box-shadow:0 6px 24px #0009}
h2{font-family:'Press Start 2P',monospace;font-size:clamp(15px,2.6vw,22px);color:#5a3418;border-bottom:3px solid #c9a227;padding-bottom:10px}
h3{font-family:'Press Start 2P',monospace;font-size:13px;color:#7a4a1e;margin:26px 0 12px}
h4{margin:6px 0;font-size:19px;color:#4a2a12}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.tablas{columns:340px;column-gap:14px;margin:12px 0}
.bloque{background:#f8eed2;border:2px solid #b98a4a;border-radius:12px;padding:14px;min-width:0;break-inside:avoid;margin:0 0 14px}
.bloque.ancho{column-span:all}
.bloque h4{margin:0 0 8px}
.bloque h4.sub{margin:12px 0 4px;font-size:16px;color:#7a4a1e}
.bloque p{margin:4px 0}
.bloque{overflow-wrap:break-word}
.bloque ul{padding-left:20px}
.bloque table{font-size:15px}
.bloque th,.bloque td{padding:5px 7px}
.card{background:#f8eed2;border:2px solid #b98a4a;border-radius:12px;padding:14px;text-align:center}
.card .ic{width:84px;height:84px;object-fit:contain;image-rendering:pixelated}
.ic-s{width:22px;height:22px;object-fit:contain;vertical-align:-5px}
.noic{display:inline-flex;align-items:center;justify-content:center;background:#d9c08a;border-radius:8px;color:#7a4a1e;font-weight:700}
.uso{color:#5a4632;margin:4px 0 10px}
.kv{display:grid;grid-template-columns:minmax(96px,42%) 1fr;gap:12px;align-items:baseline;border-top:1px dashed #c9a86a;padding:5px 0;text-align:left}
.kv.solo{display:block}
.kv.solo b{max-width:100%;text-align:left;font-weight:500}
.kv.larga{display:block}
.kv.larga span{display:block;margin-bottom:2px}
.kv.larga b{display:block}
.bioma-img{width:100%;height:190px;object-fit:cover;border:2px solid #b98a4a;border-radius:10px;image-rendering:pixelated}
.zombi-img{height:140px;max-width:100%;object-fit:contain;image-rendering:pixelated}
.card h4.sub{text-align:left;margin:12px 0 2px;font-size:16px;color:#7a4a1e}
.card .nota{text-align:left}
.uso-lista{text-align:left;margin:4px 0 10px;padding-left:18px;color:#5a4632}
.uso-lista li{margin:2px 0}
.kv span{color:#7a5a34;min-width:0;overflow-wrap:break-word}.kv b{text-align:left;font-weight:600;min-width:0;overflow-wrap:break-word}.kv .kv{border:none;padding:2px 0}
.nota{font-size:15px;color:#7a4a1e} .sin{color:#8a6a44}
table{width:100%;border-collapse:collapse;background:#f8eed2}th,td{border:1px solid #b98a4a;padding:7px 10px;text-align:left}th{background:#54341d;color:#efe0bd}
ul{margin:6px 0}footer{text-align:center;color:#d9c08a;padding:24px;font-size:15px}
.cats{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.cats a{display:flex;flex-direction:column;align-items:center;gap:12px;background:#54341d;color:#efe0bd;text-decoration:none;border:2px solid #c9a227;border-radius:14px;padding:26px 16px;font-family:'Press Start 2P',monospace;font-size:13px;text-align:center}
.cats a img{width:96px;height:96px;object-fit:contain;image-rendering:pixelated}
.cats a:hover{background:#c9a227;color:#2b1d12}
.sec.oleadas .kv{display:grid;grid-template-columns:minmax(120px,42%) 1fr;gap:12px;align-items:baseline}
.sec.oleadas .kv span{flex:none}
.sec.oleadas .kv b{max-width:none;text-align:left;overflow-wrap:break-word}
.sec.oleadas .kv.larga{display:block}
.sec.oleadas .card{text-align:left}
.sec.oleadas .card .ic{display:block;margin:0 auto}
.sec.oleadas .card h4{text-align:center}
.volver{display:inline-block;margin-top:18px;color:#7a4a1e;font-family:'Press Start 2P',monospace;font-size:11px}
"""
def nav_html(actual=''):
    links = [f'<a href="index.html"{" class=activo" if actual=="index.html" else ""}>Inicio</a>']
    for archivo,menu,_,_,_ in PAGINAS:
        links.append(f'<a href="{archivo}"{" class=activo" if actual==archivo else ""}>{menu}</a>')
    return '<nav>' + ''.join(links) + '</nav>'
def pagina(archivo,titulo,contenido,desc=''):
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{titulo} · Wiki de Última Oleada</title>
<meta name="description" content="{desc or 'Wiki oficial de Última Oleada (THE LAST WAVE): ' + titulo + '.'}">
<style>{CSS}</style></head><body>
<header><h1><a href="index.html">ÚLTIMA OLEADA</a></h1><p>Wiki oficial · THE LAST WAVE · Supervivencia y oleadas por separado · Spoilers abiertos</p></header>
{nav_html(archivo)}
<main><section class="sec{" oleadas" if archivo=="oleadas.html" else ""}"><h2>{titulo}</h2>{contenido}
<a class="volver" href="index.html">← Volver al menú</a></section></main>
<footer>Wiki de Última Oleada · Actualizada el {fecha} · Datos extraídos del código del juego</footer>
</body></html>"""
# portada: solo menú con botones e icono por sección
botones = ''.join(
  f'<a href="{archivo}"><img src="iconos/{icono}.webp" alt="">{menu}</a>'
  for archivo,menu,_,icono,_ in PAGINAS)
portada = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Wiki de Última Oleada · THE LAST WAVE</title>
<meta name="description" content="Wiki oficial de Última Oleada: supervivencia, oleadas, recetas, cocina e ingredientes, objetos, armas, biomas, enemigos, cuevas y búnker.">
<style>{CSS}</style></head><body>
<header><h1>ÚLTIMA OLEADA</h1><p>Wiki oficial · THE LAST WAVE</p></header>
<main><section class="portada"><div class="cats">{botones}</div></section></main>
<footer>Wiki de Última Oleada · Actualizada el {fecha} · Datos extraídos del código del juego</footer>
</body></html>"""
open(os.path.join(BASE,'index.html'),'w').write(portada)
print('index.html (portada menú)', len(portada), 'bytes')
for archivo,menu,titulo,icono,contenido in PAGINAS:
    doc = pagina(archivo,titulo,contenido)
    open(os.path.join(BASE,archivo),'w').write(doc)
    print(archivo, len(doc), 'bytes')
print('items', len(obj.get('items',[])), 'armas', len(obj.get('armas',[])))
