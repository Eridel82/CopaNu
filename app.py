from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import json
import os
from datetime import datetime, timedelta
from itertools import combinations
import random

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
app.secret_key = 'torneo_futbol_2026_secret_key_change_this'  # Cambiar en producción

DATA_FILE = 'torneo_data.json'

# Credenciales de administrador (cambiar estas credenciales)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'torneo2026'

def cargar_datos():
    """Carga los datos del archivo JSON"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        "equipos": {"femenil": [], "varonil": []},
        "jugadores": {"femenil": [], "varonil": []},
        "partidos": {
            "femenil": {"fase_regular": [], "fase_final": {"cuartos": [], "semifinal": [], "final": []}},
            "varonil": {"fase_regular": [], "fase_final": {"cuartos": [], "semifinal": [], "final": []}}
        },
        "configuracion": {"fase_actual": "regular", "clasificados_fase_final": 8}
    }

def guardar_datos(datos):
    """Guarda los datos en el archivo JSON"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)

def calcular_tabla_posiciones(rama):
    """Calcula la tabla de posiciones para una rama específica"""
    datos = cargar_datos()
    equipos = datos['equipos'][rama]
    partidos = datos['partidos'][rama]['fase_regular']
    
    tabla = {}
    for equipo in equipos:
        tabla[equipo['nombre']] = {
            'nombre': equipo['nombre'],
            'escudo': equipo.get('escudo', ''),
            'pj': 0, 'pg': 0, 'pe': 0, 'pp': 0,
            'gf': 0, 'gc': 0, 'dif': 0, 'pts': 0
        }
    
    for partido in partidos:
        if partido.get('jugado', False):
            local = partido['local']
            visitante = partido['visitante']
            goles_local = partido.get('goles_local', 0)
            goles_visitante = partido.get('goles_visitante', 0)
            
            if local in tabla and visitante in tabla:
                tabla[local]['pj'] += 1
                tabla[visitante]['pj'] += 1
                tabla[local]['gf'] += goles_local
                tabla[local]['gc'] += goles_visitante
                tabla[visitante]['gf'] += goles_visitante
                tabla[visitante]['gc'] += goles_local
                
                if goles_local > goles_visitante:
                    tabla[local]['pg'] += 1
                    tabla[local]['pts'] += 3
                    tabla[visitante]['pp'] += 1
                    tabla[visitante]['pts'] += 0
                elif goles_local < goles_visitante:
                    tabla[visitante]['pg'] += 1
                    tabla[visitante]['pts'] += 3
                    tabla[local]['pp'] += 1
                    tabla[local]['pts'] += 0
                else:
                    tabla[local]['pe'] += 1
                    tabla[visitante]['pe'] += 1
                    tabla[local]['pts'] += 1
                    tabla[visitante]['pts'] += 1
                
                tabla[local]['dif'] = tabla[local]['gf'] - tabla[local]['gc']
                tabla[visitante]['dif'] = tabla[visitante]['gf'] - tabla[visitante]['gc']
    
    tabla_ordenada = sorted(tabla.values(), 
                           key=lambda x: (x['pts'], x['dif'], x['gf']), 
                           reverse=True)
    return tabla_ordenada

def calcular_goleadores(rama):
    """Calcula la tabla de goleadores para una rama específica"""
    datos = cargar_datos()
    partidos = datos['partidos'][rama]['fase_regular']
    
    goleadores = {}
    for partido in partidos:
        if partido.get('jugado', False) and 'goleadores' in partido:
            for gol in partido['goleadores']:
                jugador = gol['jugador']
                equipo = gol['equipo']
                key = f"{jugador}|{equipo}"
                if key not in goleadores:
                    goleadores[key] = {
                        'jugador': jugador,
                        'equipo': equipo,
                        'goles': 0
                    }
                goleadores[key]['goles'] += 1
    
    goleadores_ordenados = sorted(goleadores.values(), 
                                  key=lambda x: x['goles'], 
                                  reverse=True)
    return goleadores_ordenados

@app.route('/')
def index():
    """Página de inicio"""
    return render_template('index.html')

@app.route('/equipos')
def equipos():
    """Página de gestión de equipos - requiere login de administrador"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    datos = cargar_datos()
    return render_template('equipos.html', 
                         equipos_femenil=datos['equipos']['femenil'],
                         equipos_varonil=datos['equipos']['varonil'])

@app.route('/api/equipos', methods=['POST'])
def agregar_equipo():
    """API para agregar un nuevo equipo - requiere autenticación"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'No autorizado'}), 401
    
    datos = cargar_datos()
    equipo_data = request.json
    
    rama = equipo_data.get('rama')
    nombre = equipo_data.get('nombre', '').strip()
    escudo = equipo_data.get('escudo', '').strip()
    
    # Validar que no exista el equipo
    equipos_existentes = [e['nombre'].lower() for e in datos['equipos'][rama]]
    if nombre.lower() in equipos_existentes:
        return jsonify({'error': 'El equipo ya existe en esta rama'}), 400
    
    nuevo_equipo = {
        'id': len(datos['equipos'][rama]) + 1,
        'nombre': nombre,
        'escudo': escudo
    }
    
    datos['equipos'][rama].append(nuevo_equipo)
    guardar_datos(datos)
    
    return jsonify({'success': True, 'equipo': nuevo_equipo})

@app.route('/api/equipos/<rama>/<int:equipo_id>', methods=['DELETE'])
def eliminar_equipo(rama, equipo_id):
    """API para eliminar un equipo - requiere autenticación"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'No autorizado'}), 401
    
    datos = cargar_datos()
    datos['equipos'][rama] = [e for e in datos['equipos'][rama] if e['id'] != equipo_id]
    guardar_datos(datos)
    return jsonify({'success': True})

@app.route('/api/equipos/<rama>/<int:equipo_id>', methods=['PUT'])
def editar_equipo(rama, equipo_id):
    """API para editar un equipo - requiere autenticación"""
    if not session.get('admin_logged_in'):
        return jsonify({'error': 'No autorizado'}), 401
    
    datos = cargar_datos()
    equipo_data = request.json
    
    for equipo in datos['equipos'][rama]:
        if equipo['id'] == equipo_id:
            equipo['nombre'] = equipo_data.get('nombre', equipo['nombre'])
            equipo['escudo'] = equipo_data.get('escudo', equipo.get('escudo', ''))
            break
    
    guardar_datos(datos)
    return jsonify({'success': True})

@app.route('/calendario')
def calendario():
    """Página del calendario de partidos"""
    datos = cargar_datos()
    return render_template('calendario.html',
                         partidos_femenil=datos['partidos']['femenil']['fase_regular'],
                         partidos_varonil=datos['partidos']['varonil']['fase_regular'])

@app.route('/api/partidos/generar', methods=['POST'])
def generar_partidos():
    """API para generar enfrentamientos automáticamente"""
    datos = cargar_datos()
    config = request.json
    
    rama = config.get('rama')
    tipo = config.get('tipo', 'ida_vuelta')  # 'ida_vuelta' o 'solo_ida'
    fecha_inicio = config.get('fecha_inicio')
    
    equipos = datos['equipos'][rama]
    if len(equipos) < 2:
        return jsonify({'error': 'Se necesitan al menos 2 equipos'}), 400
    
    partidos = []
    fecha_actual = datetime.strptime(fecha_inicio, '%Y-%m-%d')
    
    # Asegurar que comience en lunes
    while fecha_actual.weekday() != 0:  # 0 = Lunes
        fecha_actual += timedelta(days=1)
    
    # Generar enfrentamientos
    nombres_equipos = [e['nombre'] for e in equipos]
    enfrentamientos = list(combinations(nombres_equipos, 2))
    
    # Si es ida y vuelta, duplicar enfrentamientos
    if tipo == 'ida_vuelta':
        enfrentamientos_vuelta = [(v, l) for l, v in enfrentamientos]
        enfrentamientos = enfrentamientos + enfrentamientos_vuelta
    
    # Agendar partidos: 4 por semana (lunes, martes, miércoles, jueves)
    dias_juego = [0, 1, 2, 3]  # Lunes=0, Martes=1, Miércoles=2, Jueves=3
    partidos_por_semana = 4
    jornada = 1
    contador_partidos_jornada = 0
    dia_index = 0
    
    for i, (local, visitante) in enumerate(enfrentamientos):
        # Calcular qué día de la semana corresponde
        dia_semana = dias_juego[dia_index % len(dias_juego)]
        
        # Calcular la fecha basada en semanas completas
        semanas_completas = dia_index // partidos_por_semana
        fecha_partido = fecha_actual + timedelta(weeks=semanas_completas, days=dia_semana)
        
        partido = {
            'id': len(datos['partidos'][rama]['fase_regular']) + i + 1,
            'local': local,
            'visitante': visitante,
            'fecha': fecha_partido.strftime('%Y-%m-%d'),
            'hora': '19:00',  # Hora estándar para partidos entre semana
            'jornada': jornada,
            'arbitro': '',
            'jugado': False,
            'goles_local': 0,
            'goles_visitante': 0,
            'goleadores': []
        }
        partidos.append(partido)
        
        contador_partidos_jornada += 1
        dia_index += 1
        
        # Cambiar de jornada cada 4 partidos
        if contador_partidos_jornada >= partidos_por_semana:
            jornada += 1
            contador_partidos_jornada = 0
    
    datos['partidos'][rama]['fase_regular'] = partidos
    guardar_datos(datos)
    
    return jsonify({'success': True, 'partidos': len(partidos)})

@app.route('/api/partidos/<rama>/<int:partido_id>', methods=['PUT'])
def actualizar_partido(rama, partido_id):
    """API para actualizar información de un partido"""
    datos = cargar_datos()
    partido_data = request.json
    
    for partido in datos['partidos'][rama]['fase_regular']:
        if partido['id'] == partido_id:
            # Actualizar campos básicos (fecha, hora, árbitro)
            if 'fecha' in partido_data:
                partido['fecha'] = partido_data['fecha']
            if 'hora' in partido_data:
                partido['hora'] = partido_data['hora']
            if 'arbitro' in partido_data:
                partido['arbitro'] = partido_data['arbitro']
            
            # Si se están registrando resultados
            if 'goles_local' in partido_data:
                partido['goles_local'] = partido_data['goles_local']
                partido['goles_visitante'] = partido_data['goles_visitante']
                partido['jugado'] = True
                partido['goleadores'] = partido_data.get('goleadores', [])
            
            break
    
    guardar_datos(datos)
    return jsonify({'success': True})

@app.route('/resultados')
def resultados():
    """Página para registrar resultados"""
    datos = cargar_datos()
    return render_template('resultados.html',
                         partidos_femenil=datos['partidos']['femenil']['fase_regular'],
                         partidos_varonil=datos['partidos']['varonil']['fase_regular'],
                         equipos_femenil=datos['equipos']['femenil'],
                         equipos_varonil=datos['equipos']['varonil'])

@app.route('/tablas')
def tablas():
    """Página de tablas de posiciones"""
    tabla_femenil = calcular_tabla_posiciones('femenil')
    tabla_varonil = calcular_tabla_posiciones('varonil')
    
    return render_template('tablas.html',
                         tabla_femenil=tabla_femenil,
                         tabla_varonil=tabla_varonil)

@app.route('/goleadores')
def goleadores():
    """Página de tabla de goleadores"""
    goleadores_femenil = calcular_goleadores('femenil')
    goleadores_varonil = calcular_goleadores('varonil')
    
    return render_template('goleadores.html',
                         goleadores_femenil=goleadores_femenil,
                         goleadores_varonil=goleadores_varonil)

@app.route('/fase-final')
def fase_final():
    """Página de la fase final del torneo"""
    datos = cargar_datos()
    
    # Obtener clasificados de cada rama
    tabla_femenil = calcular_tabla_posiciones('femenil')
    tabla_varonil = calcular_tabla_posiciones('varonil')
    
    clasificados_femenil = tabla_femenil[:8] if len(tabla_femenil) >= 8 else tabla_femenil
    clasificados_varonil = tabla_varonil[:8] if len(tabla_varonil) >= 8 else tabla_varonil
    
    return render_template('fase_final.html',
                         clasificados_femenil=clasificados_femenil,
                         clasificados_varonil=clasificados_varonil,
                         partidos_femenil=datos['partidos']['femenil']['fase_final'],
                         partidos_varonil=datos['partidos']['varonil']['fase_final'])

@app.route('/api/fase-final/generar', methods=['POST'])
def generar_fase_final():
    """API para generar la fase final del torneo"""
    datos = cargar_datos()
    config = request.json
    rama = config.get('rama')
    
    # Obtener clasificados
    tabla = calcular_tabla_posiciones(rama)
    clasificados = tabla[:8] if len(tabla) >= 8 else tabla
    
    if len(clasificados) < 8:
        return jsonify({'error': 'Se necesitan al menos 8 equipos clasificados'}), 400
    
    # Generar cuartos de final (1 vs 8, 2 vs 7, 3 vs 6, 4 vs 5)
    cuartos = []
    emparejamientos = [(0, 7), (1, 6), (2, 5), (3, 4)]
    
    for i, (pos1, pos2) in enumerate(emparejamientos):
        cuartos.append({
            'id': i + 1,
            'local': clasificados[pos1]['nombre'],
            'visitante': clasificados[pos2]['nombre'],
            'fecha': '',
            'hora': '16:00',
            'arbitro': '',
            'jugado': False,
            'goles_local': 0,
            'goles_visitante': 0,
            'ganador': ''
        })
    
    datos['partidos'][rama]['fase_final']['cuartos'] = cuartos
    datos['partidos'][rama]['fase_final']['semifinal'] = []
    datos['partidos'][rama]['fase_final']['final'] = []
    guardar_datos(datos)
    
    return jsonify({'success': True})

@app.route('/admin')
def admin():
    """Panel de administrador - requiere login"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    datos = cargar_datos()
    return render_template('admin.html',
                         equipos_femenil=datos['equipos']['femenil'],
                         equipos_varonil=datos['equipos']['varonil'],
                         partidos_femenil=datos['partidos']['femenil']['fase_regular'],
                         partidos_varonil=datos['partidos']['varonil']['fase_regular'])

@app.route('/editar-calendario')
def editar_calendario():
    """Página para editar fechas y horarios - requiere login de administrador"""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    datos = cargar_datos()
    return render_template('editar_calendario.html',
                         partidos_femenil=datos['partidos']['femenil']['fase_regular'],
                         partidos_varonil=datos['partidos']['varonil']['fase_regular'])

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Página de login del administrador"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return render_template('admin_login.html', error='Usuario o contraseña incorrectos')
    
    return render_template('admin_login.html', error=None)

@app.route('/admin/logout')
def admin_logout():
    """Cerrar sesión del administrador"""
    session.pop('admin_logged_in', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
