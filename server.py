#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Web Simples para Ponto Eletrônico
Funciona sem dependências externas
"""

import http.server
import socketserver
import os
import json
import sqlite3
import uuid
import sys
import calendar
from datetime import datetime, date, timedelta
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# Corrigir encoding no Windows
if sys.stdout.encoding and sys.stdout.encoding.lower() == 'utf-8':
    pass
else:
    import io
    if hasattr(sys.stdout, 'buffer'):
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', line_buffering=True)

PORT = int(os.environ.get('PONTO_PORT', 3000))
DATABASE = os.environ.get('PONTO_DB', 'data/ponto.db')

# Batidas registradas no dia (o almoço é fixo e automático)
TIPOS = ['entrada', 'saida']
TIPOS_NOME = {
    'entrada': 'Entrada',
    'saida': 'Saída',
}
ALMOCO_INICIO = '11:00:00'
ALMOCO_FIM = '12:00:00'
DIAS_SEMANA = ['SEGUNDA-FEIRA', 'TERCA-FEIRA', 'QUARTA-FEIRA', 'QUINTA-FEIRA',
               'SEXTA-FEIRA', 'SABADO', 'DOMINGO']
MESES = ['JANEIRO', 'FEVEREIRO', 'MARÇO', 'ABRIL', 'MAIO', 'JUNHO', 'JULHO', 'AGOSTO',
         'SETEMBRO', 'OUTUBRO', 'NOVEMBRO', 'DEZEMBRO']
# Jornada padrão em horas (segunda a domingo)
JORNADA_PADRAO = [9, 9, 9, 9, 8, 0, 0]
# Feriados nacionais fixos (MM-DD)
FERIADOS_PADRAO = [
    ('01-01', 'CONFRATERNIZACAO UNIVERSAL'), ('04-21', 'TIRADENTES'),
    ('05-01', 'DIA DO TRABALHO'), ('09-07', 'INDEPENDENCIA DO BRASIL'),
    ('10-12', 'NOSSA SENHORA APARECIDA'), ('11-02', 'FINADOS'),
    ('11-15', 'PROCLAMACAO DA REPUBLICA'), ('11-20', 'CONSCIENCIA NEGRA'),
    ('12-25', 'NATAL'),
]

class PontoElectronicoHandler(http.server.SimpleHTTPRequestHandler):
    """Handler para requisições HTTP"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(Path(__file__).resolve().parent / 'public'), **kwargs)

    def do_GET(self):
        """Processar requisições GET"""
        parsed = urlparse(self.path)
        
        # API endpoints
        if parsed.path.startswith('/api/'):
            self.handle_api_get(parsed)
        else:
            # Servir arquivos estáticos
            super().do_GET()
    
    def do_POST(self):
        """Processar requisições POST"""
        parsed = urlparse(self.path)
        
        if parsed.path.startswith('/api/'):
            # Ler corpo da requisição
            content_length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(content_length)
            
            try:
                data = json.loads(body) if body else {}
            except:
                data = {}
            
            self.handle_api_post(parsed, data)
        else:
            self.send_error(404)
    
    def handle_api_get(self, parsed):
        """Processar GET de API"""
        path = parsed.path
        query = parse_qs(parsed.query)
        
        try:
            if path == '/api/auth/valida':
                usuario_id = query.get('usuarioId', [None])[0]
                self.validate_session(usuario_id)
            
            elif path == '/api/registros/dia':
                usuario_id = query.get('usuario_id', [None])[0]
                self.get_registros_dia(usuario_id)
            
            elif path == '/api/registros/historico':
                usuario_id = query.get('usuario_id', [None])[0]
                dias = query.get('dias', ['30'])[0]
                self.get_historico(usuario_id, dias)
            
            elif path == '/api/usuarios/':
                self.get_usuarios()

            elif path == '/api/config':
                self.get_config()

            elif path == '/api/feriados':
                self.get_feriados(query.get('ano', [str(date.today().year)])[0])

            elif path == '/api/atestados':
                self.get_atestados(query.get('usuario_id', [None])[0], query.get('ano', [None])[0])

            elif path == '/api/relatorio':
                usuario_id = query.get('usuario_id', [None])[0]
                mes = query.get('mes', [None])[0]
                self.get_relatorio(usuario_id, mes)
            
            else:
                self.send_json({'erro': 'Endpoint não encontrado'}, 404)
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def handle_api_post(self, parsed, data):
        """Processar POST de API"""
        path = parsed.path
        
        try:
            if path == '/api/auth/login':
                self.login(data)
            
            elif path == '/api/registros/registrar':
                self.registrar_ponto(data)
            
            elif path == '/api/usuarios/criar':
                self.criar_usuario(data)

            elif path == '/api/config':
                self.salvar_config(data)

            elif path == '/api/feriados':
                self.salvar_feriado(data)

            elif path == '/api/feriados/remover':
                self.remover_feriado(data)

            elif path == '/api/atestados':
                self.salvar_atestado(data)

            elif path == '/api/atestados/remover':
                self.remover_atestado(data)

            elif path == '/api/registros/manual':
                self.registro_manual(data)
            
            else:
                self.send_json({'erro': 'Endpoint não encontrado'}, 404)
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def login(self, data):
        """Autenticar usuário"""
        email = data.get('email')
        senha = data.get('senha')
        
        if not email or not senha:
            return self.send_json({'erro': 'Email e senha obrigatórios'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT id, nome, email, matricula, departamento, cpf, admin FROM usuarios WHERE email = ? AND senha = ? AND ativo = 1',
                (email, senha)
            )
            
            usuario = cursor.fetchone()
            conn.close()
            
            if not usuario:
                return self.send_json({'erro': 'Email ou senha inválidos'}, 401)
            
            self.send_json({
                'sucesso': True,
                'usuario': dict(usuario)
            })
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def validate_session(self, usuario_id):
        """Validar sessão do usuário"""
        if not usuario_id:
            return self.send_json({'erro': 'usuarioId obrigatório'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT id, nome, email, matricula, departamento, cpf, admin FROM usuarios WHERE id = ? AND ativo = 1',
                (usuario_id,)
            )
            
            usuario = cursor.fetchone()
            conn.close()
            
            if not usuario:
                return self.send_json({'erro': 'Sessão inválida'}, 401)
            
            self.send_json({'valido': True, 'usuario': dict(usuario)})
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def registrar_ponto(self, data):
        """Registrar entrada ou saída"""
        usuario_id = data.get('usuario_id')
        tipo = data.get('tipo')
        
        if not usuario_id or not tipo:
            return self.send_json({'erro': 'usuario_id e tipo obrigatórios'}, 400)
        
        if tipo not in TIPOS:
            return self.send_json({'erro': 'Tipo de registro inválido'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            cursor.execute('SELECT id FROM usuarios WHERE id = ?', (usuario_id,))
            if not cursor.fetchone():
                conn.close()
                return self.send_json({'erro': 'Usuário não encontrado'}, 404)
            
            # Só permite registrar uma batida posterior à última do dia (evita duplicidade)
            cursor.execute(
                '''SELECT tipo FROM registros
                   WHERE usuario_id = ? AND DATE(data_hora) = DATE('now', 'localtime')''',
                (usuario_id,)
            )
            feitos = [TIPOS.index(r[0]) for r in cursor.fetchall() if r[0] in TIPOS]
            if feitos and TIPOS.index(tipo) <= max(feitos):
                conn.close()
                return self.send_json(
                    {'erro': f'{TIPOS_NOME[tipo]} já registrada ou fora de ordem'}, 400)
            
            cursor.execute(
                "INSERT INTO registros (usuario_id, tipo, ip_address, data_hora) VALUES (?, ?, ?, datetime('now', 'localtime'))",
                (usuario_id, tipo, self.client_address[0])
            )
            
            conn.commit()
            conn.close()
            
            self.send_json({
                'sucesso': True,
                'mensagem': f'{TIPOS_NOME[tipo]} registrada com sucesso'
            })
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def get_registros_dia(self, usuario_id):
        """Obter registros do dia"""
        if not usuario_id:
            return self.send_json({'erro': 'usuario_id obrigatório'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                '''SELECT id, tipo, data_hora FROM registros 
                   WHERE usuario_id = ? AND tipo IN ('entrada', 'saida')
                     AND DATE(data_hora) = DATE('now', 'localtime')
                   ORDER BY data_hora ASC''',
                (usuario_id,)
            )
            
            registros = [dict(r) for r in cursor.fetchall()]
            conn.close()
            
            self.send_json({'registros': registros})
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def get_historico(self, usuario_id, dias):
        """Obter histórico de registros"""
        if not usuario_id:
            return self.send_json({'erro': 'usuario_id obrigatório'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                '''SELECT id, tipo, data_hora FROM registros 
                   WHERE usuario_id = ? AND tipo IN ('entrada', 'saida')
                     AND DATE(data_hora) >= DATE('now', 'localtime', '-' || ? || ' days')
                   ORDER BY data_hora DESC''',
                (usuario_id, dias)
            )
            
            registros = [dict(r) for r in cursor.fetchall()]
            conn.close()
            
            self.send_json({'registros': registros})
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def get_usuarios(self):
        """Listar todos os usuários"""
        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT id, nome, email, matricula, departamento, cpf, admin, ativo FROM usuarios ORDER BY nome'
            )
            
            usuarios = [dict(u) for u in cursor.fetchall()]
            conn.close()
            
            self.send_json({'usuarios': usuarios})
        
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def criar_usuario(self, data):
        """Criar novo usuário"""
        nome = data.get('nome')
        email = data.get('email')
        senha = data.get('senha')
        
        if not nome or not email or not senha:
            return self.send_json({'erro': 'Nome, email e senha obrigatórios'}, 400)
        
        try:
            conn = sqlite3.connect(DATABASE)
            cursor = conn.cursor()
            
            cursor.execute(
                '''INSERT INTO usuarios (nome, email, senha, matricula, departamento, cpf, admin)
                   VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (nome, email, senha, data.get('matricula') or None, data.get('departamento', ''),
                 data.get('cpf', ''), 1 if data.get('admin') else 0)
            )
            
            conn.commit()
            conn.close()
            
            self.send_json({
                'sucesso': True,
                'mensagem': 'Usuário criado com sucesso'
            })
        
        except sqlite3.IntegrityError:
            self.send_json({'erro': 'Email ou matrícula já existe'}, 400)
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)
    
    def get_config(self):
        """Obter configurações do relatório"""
        try:
            conn = sqlite3.connect(DATABASE)
            cfg = ler_config(conn)
            conn.close()
            self.send_json(cfg)
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def salvar_config(self, data):
        """Salvar cabeçalho e jornada semanal do relatório"""
        try:
            jornada = [float(x) for x in data.get('jornada', [])]
            if len(jornada) != 7 or any(h < 0 or h > 24 for h in jornada):
                return self.send_json({'erro': 'Jornada deve ter 7 valores entre 0 e 24 horas'}, 400)

            conn = sqlite3.connect(DATABASE)
            for chave, valor in (
                ('empregador', (data.get('empregador') or '').strip()),
                ('endereco', (data.get('endereco') or '').strip()),
                ('jornada', ','.join(f'{h:g}' for h in jornada)),
            ):
                conn.execute('INSERT OR REPLACE INTO config (chave, valor) VALUES (?, ?)', (chave, valor))
            conn.commit()
            conn.close()
            self.send_json({'sucesso': True, 'mensagem': 'Configurações salvas'})
        except (TypeError, ValueError):
            self.send_json({'erro': 'Dados inválidos'}, 400)
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def get_feriados(self, ano):
        """Feriados de um ano (os anuais são expandidos para o ano pedido)"""
        try:
            ano = int(ano)
            conn = sqlite3.connect(DATABASE)
            itens = []
            for chave, descricao in conn.execute('SELECT data, descricao FROM feriados'):
                anual = len(chave) == 5
                try:
                    dia = date.fromisoformat(f'{ano}-{chave}' if anual else chave)
                except ValueError:
                    continue
                if dia.year == ano:
                    itens.append({
                        'data': dia.isoformat(), 'chave': chave, 'descricao': descricao,
                        'anual': anual, 'dia_semana': DIAS_SEMANA[dia.weekday()],
                    })
            conn.close()
            itens.sort(key=lambda i: i['data'])
            self.send_json({'ano': ano, 'feriados': itens})
        except (TypeError, ValueError):
            self.send_json({'erro': 'ano inválido'}, 400)
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def salvar_feriado(self, data):
        """Lançar feriado em uma data (opcionalmente repetindo todo ano)"""
        try:
            dia = date.fromisoformat((data.get('data') or '').strip())
        except ValueError:
            return self.send_json({'erro': 'Data inválida'}, 400)

        descricao = (data.get('descricao') or 'FERIADO').strip().upper()
        chave = dia.strftime('%m-%d') if data.get('anual') else dia.isoformat()

        try:
            conn = sqlite3.connect(DATABASE)
            conn.execute('INSERT OR REPLACE INTO feriados (data, descricao) VALUES (?, ?)', (chave, descricao))
            conn.commit()
            conn.close()
            self.send_json({'sucesso': True, 'mensagem': 'Feriado lançado'})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def remover_feriado(self, data):
        """Remover feriado pela chave armazenada"""
        try:
            conn = sqlite3.connect(DATABASE)
            apagados = conn.execute('DELETE FROM feriados WHERE data = ?', (data.get('chave'),)).rowcount
            conn.commit()
            conn.close()
            if not apagados:
                return self.send_json({'erro': 'Feriado não encontrado'}, 404)
            self.send_json({'sucesso': True, 'mensagem': 'Feriado removido'})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def get_atestados(self, usuario_id, ano):
        """Listar atestados (filtra por funcionário e/ou ano)"""
        try:
            filtros, params = [], []
            if usuario_id:
                filtros.append('a.usuario_id = ?')
                params.append(usuario_id)
            if ano:
                filtros.append('substr(a.data_inicio, 1, 4) <= ? AND substr(a.data_fim, 1, 4) >= ?')
                params += [ano, ano]

            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            consulta = '''SELECT a.id, a.usuario_id, u.nome, a.data_inicio, a.data_fim,
                                 a.horas_abonadas, a.descricao
                          FROM atestados a JOIN usuarios u ON u.id = a.usuario_id'''
            if filtros:
                consulta += ' WHERE ' + ' AND '.join(filtros)
            consulta += ' ORDER BY a.data_inicio DESC, a.id DESC'
            atestados = [dict(r) for r in conn.execute(consulta, params)]
            conn.close()
            self.send_json({'atestados': atestados})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def salvar_atestado(self, data):
        """Lançar atestado (dias inteiros ou horas abonadas em um único dia)"""
        try:
            inicio = date.fromisoformat((data.get('data_inicio') or '').strip())
            fim = date.fromisoformat((data.get('data_fim') or data.get('data_inicio') or '').strip())
        except ValueError:
            return self.send_json({'erro': 'Datas inválidas'}, 400)

        if fim < inicio:
            return self.send_json({'erro': 'A data final não pode ser anterior à inicial'}, 400)
        if (fim - inicio).days > 365:
            return self.send_json({'erro': 'Período do atestado muito longo'}, 400)

        horas = data.get('horas_abonadas')
        try:
            horas = float(horas) if horas not in (None, '') else None
        except (TypeError, ValueError):
            return self.send_json({'erro': 'Horas abonadas inválidas'}, 400)
        if horas is not None:
            if not 0 < horas <= 24:
                return self.send_json({'erro': 'Horas abonadas deve ficar entre 0 e 24'}, 400)
            if inicio != fim:
                return self.send_json({'erro': 'Horas abonadas só valem para um único dia'}, 400)

        try:
            conn = sqlite3.connect(DATABASE)
            if not conn.execute('SELECT 1 FROM usuarios WHERE id = ?', (data.get('usuario_id'),)).fetchone():
                conn.close()
                return self.send_json({'erro': 'Usuário não encontrado'}, 404)

            conn.execute(
                '''INSERT INTO atestados (usuario_id, data_inicio, data_fim, horas_abonadas, descricao)
                   VALUES (?, ?, ?, ?, ?)''',
                (data['usuario_id'], inicio.isoformat(), fim.isoformat(), horas,
                 (data.get('descricao') or '').strip())
            )
            conn.commit()
            conn.close()
            self.send_json({'sucesso': True, 'mensagem': 'Atestado lançado'})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def remover_atestado(self, data):
        """Remover atestado"""
        try:
            conn = sqlite3.connect(DATABASE)
            apagados = conn.execute('DELETE FROM atestados WHERE id = ?', (data.get('id'),)).rowcount
            conn.commit()
            conn.close()
            if not apagados:
                return self.send_json({'erro': 'Atestado não encontrado'}, 404)
            self.send_json({'sucesso': True, 'mensagem': 'Atestado removido'})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def registro_manual(self, data):
        """Lançar ou remover uma batida de um dia (ajuste do administrador)"""
        usuario_id = data.get('usuario_id')
        dia = data.get('data')
        tipo = data.get('tipo')
        hora = (data.get('hora') or '').strip()

        if tipo not in TIPOS:
            return self.send_json({'erro': 'Tipo de registro inválido'}, 400)

        try:
            datetime.strptime(dia or '', '%Y-%m-%d')
            if hora:
                hora = hora if hora.count(':') == 2 else hora + ':00'
                datetime.strptime(hora, '%H:%M:%S')
        except ValueError:
            return self.send_json({'erro': 'Data ou hora inválida'}, 400)

        try:
            conn = sqlite3.connect(DATABASE)
            if not conn.execute('SELECT 1 FROM usuarios WHERE id = ?', (usuario_id,)).fetchone():
                conn.close()
                return self.send_json({'erro': 'Usuário não encontrado'}, 404)

            conn.execute(
                'DELETE FROM registros WHERE usuario_id = ? AND tipo = ? AND substr(data_hora, 1, 10) = ?',
                (usuario_id, tipo, dia)
            )
            if hora:
                conn.execute(
                    "INSERT INTO registros (usuario_id, tipo, ip_address, data_hora) VALUES (?, ?, 'manual', ?)",
                    (usuario_id, tipo, f'{dia} {hora}')
                )
            conn.commit()
            conn.close()
            acao = 'lançamento salvo' if hora else 'lançamento removido'
            self.send_json({'sucesso': True, 'mensagem': f'{TIPOS_NOME[tipo]}: {acao}'})
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def get_relatorio(self, usuario_id, mes):
        """Relatório mensal de ponto"""
        try:
            datetime.strptime(mes or '', '%Y-%m')
        except ValueError:
            return self.send_json({'erro': 'mes deve estar no formato AAAA-MM'}, 400)

        try:
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            usuario = conn.execute(
                'SELECT id, nome, matricula, cpf FROM usuarios WHERE id = ?', (usuario_id,)
            ).fetchone()
            if not usuario:
                conn.close()
                return self.send_json({'erro': 'Usuário não encontrado'}, 404)

            relatorio = gerar_relatorio(conn, dict(usuario), mes)
            conn.close()
            self.send_json(relatorio)
        except Exception as e:
            self.send_json({'erro': str(e)}, 500)

    def send_json(self, data, status=200):
        """Enviar resposta JSON"""
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def end_headers(self):
        """Adicionar headers CORS"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    
    def do_OPTIONS(self):
        """Processar requisições OPTIONS (CORS)"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def init_database():
    """Inicializar banco de dados"""
    Path(DATABASE).parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    # Tabela de usuários
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            matricula TEXT UNIQUE,
            departamento TEXT,
            ativo INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    colunas = [c[1] for c in cursor.execute('PRAGMA table_info(usuarios)')]
    if 'cpf' not in colunas:
        cursor.execute("ALTER TABLE usuarios ADD COLUMN cpf TEXT DEFAULT ''")
    if 'admin' not in colunas:
        cursor.execute('ALTER TABLE usuarios ADD COLUMN admin INTEGER DEFAULT 0')
    
    # Bancos antigos aceitavam só entrada/saida: recriar a tabela com as 4 batidas
    existente = cursor.execute(
        "SELECT sql FROM sqlite_master WHERE type='table' AND name='registros'"
    ).fetchone()
    migrar = bool(existente and 'inicio_almoco' not in existente[0])
    if migrar:
        cursor.execute('ALTER TABLE registros RENAME TO registros_old')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            tipo TEXT CHECK(tipo IN ('entrada', 'inicio_almoco', 'fim_almoco', 'saida')) NOT NULL,
            data_hora DATETIME DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            localizacao TEXT,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    ''')

    if migrar:
        cursor.execute('''
            INSERT INTO registros (id, usuario_id, tipo, data_hora, ip_address, localizacao)
            SELECT id, usuario_id, tipo, data_hora, ip_address, localizacao FROM registros_old
        ''')
        cursor.execute('DROP TABLE registros_old')

    cursor.execute('CREATE TABLE IF NOT EXISTS config (chave TEXT PRIMARY KEY, valor TEXT)')
    cursor.execute('CREATE TABLE IF NOT EXISTS feriados (data TEXT PRIMARY KEY, descricao TEXT NOT NULL)')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS atestados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            data_inicio TEXT NOT NULL,
            data_fim TEXT NOT NULL,
            horas_abonadas REAL,
            descricao TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    ''')

    # Feriados fixos e jornada padrão só na primeira execução
    if not cursor.execute('SELECT 1 FROM config WHERE chave = ?', ('jornada',)).fetchone():
        cursor.execute('INSERT INTO config (chave, valor) VALUES (?, ?)',
                       ('jornada', ','.join(str(h) for h in JORNADA_PADRAO)))
        cursor.executemany('INSERT OR IGNORE INTO feriados (data, descricao) VALUES (?, ?)', FERIADOS_PADRAO)
    
    # Inserir admin padrão
    cursor.execute('''
        INSERT OR IGNORE INTO usuarios (nome, email, senha, matricula, departamento)
        VALUES (?, ?, ?, ?, ?)
    ''', ('Admin', 'admin@ponto.local', '123456', '001', 'Administração'))
    cursor.execute("UPDATE usuarios SET admin = 1 WHERE email = 'admin@ponto.local'")
    
    conn.commit()
    conn.close()
    
    print('[OK] Banco de dados inicializado')

def ler_config(conn):
    """Ler configurações do relatório (cabeçalho, jornada e feriados)"""
    cfg = dict(conn.execute('SELECT chave, valor FROM config').fetchall())
    try:
        jornada = [float(x) for x in cfg.get('jornada', '').split(',')]
    except ValueError:
        jornada = []
    if len(jornada) != 7:
        jornada = [float(h) for h in JORNADA_PADRAO]
    feriados = [{'data': d, 'descricao': desc}
                for d, desc in conn.execute('SELECT data, descricao FROM feriados ORDER BY substr(data, -5), data')]
    return {
        'empregador': cfg.get('empregador', ''),
        'endereco': cfg.get('endereco', ''),
        'jornada': jornada,
        'feriados': feriados,
    }

def hms(segundos, horas_pad=2):
    """Formatar segundos como HH:MM:SS"""
    segundos = int(segundos)
    return f'{segundos // 3600:0{horas_pad}d}:{segundos % 3600 // 60:02d}:{segundos % 60:02d}'

def para_segundos(hora):
    h, m, s = (int(x) for x in hora.split(':'))
    return h * 3600 + m * 60 + s

def gerar_relatorio(conn, usuario, mes):
    """Montar o relatório mensal de ponto de um funcionário"""
    ano, mes_num = (int(x) for x in mes.split('-'))
    ultimo_dia = date(ano, mes_num, calendar.monthrange(ano, mes_num)[1])
    hoje = date.today()
    fim = min(ultimo_dia, hoje)

    cfg = ler_config(conn)
    jornada = cfg['jornada']
    feriados = {f['data']: f['descricao'] for f in cfg['feriados']}

    # Primeira batida de cada tipo em cada dia
    batidas = {}
    consulta = conn.execute(
        '''SELECT tipo, data_hora FROM registros
           WHERE usuario_id = ? AND tipo IN ('entrada', 'saida')
             AND substr(data_hora, 1, 10) BETWEEN ? AND ?
           ORDER BY data_hora''',
        (usuario['id'], f'{ano:04d}-{mes_num:02d}-01', ultimo_dia.isoformat())
    )
    for tipo, data_hora in consulta:
        batidas.setdefault(data_hora[:10], {}).setdefault(tipo, data_hora[11:19])

    # Dias cobertos por atestado (o dia inteiro prevalece sobre horas abonadas)
    primeiro_dia = date(ano, mes_num, 1)
    abonos = {}
    consulta = conn.execute(
        '''SELECT data_inicio, data_fim, horas_abonadas, descricao FROM atestados
           WHERE usuario_id = ? AND data_inicio <= ? AND data_fim >= ?''',
        (usuario['id'], ultimo_dia.isoformat(), primeiro_dia.isoformat())
    )
    for inicio, fim_atestado, horas, descricao in consulta:
        d = max(date.fromisoformat(inicio), primeiro_dia)
        limite = min(date.fromisoformat(fim_atestado), ultimo_dia)
        while d <= limite:
            if d.isoformat() not in abonos or horas is None:
                abonos[d.isoformat()] = (horas, descricao)
            d += timedelta(days=1)

    linhas = []
    total = {'a_trabalhar': 0, 'trabalhadas': 0, 'extras': 0, 'nao_trab': 0}
    dia = date(ano, mes_num, 1)

    while dia <= fim:
        iso = dia.isoformat()
        semana = dia.weekday()
        feriado = feriados.get(iso) or feriados.get(dia.strftime('%m-%d'))
        jornada_dia = int(round(jornada[semana] * 3600))
        marcadas = batidas.get(iso, {})

        # Atestado: dia inteiro zera a jornada; horas abonadas reduzem a jornada do dia
        abono = abonos.get(iso)
        abono_total = abono is not None and abono[0] is None
        previsto_dia = jornada_dia
        obs_abono = ''
        if abono:
            desc = (abono[1] or '').upper()
            obs_abono = desc if desc.startswith('ATESTADO') else 'ATESTADO' + (f' - {desc}' if desc else '')
            if abono[0] is not None:
                previsto_dia = max(0, jornada_dia - int(round(abono[0] * 3600)))
                obs_abono += f' ({abono[0]:g}H ABONADAS)'

        linha = {
            'data': dia.strftime('%d/%m/%Y'),
            'dia_semana': DIAS_SEMANA[semana],
            'entrada': marcadas.get('entrada', ''),
            'inicio_almoco': ALMOCO_INICIO if 'entrada' in marcadas else '',
            'fim_almoco': ALMOCO_FIM if 'entrada' in marcadas else '',
            'saida': marcadas.get('saida', ''),
            'a_trabalhar': '', 'trabalhadas': '', 'extras': '', 'nao_trab': '', 'obs': '',
        }

        if not marcadas:
            if jornada_dia == 0:
                linha['obs'] = '*** DESCANSO REMUNERADO'
            elif feriado or abono_total:
                for campo in ('entrada', 'inicio_almoco', 'fim_almoco', 'saida',
                              'a_trabalhar', 'trabalhadas', 'extras', 'nao_trab'):
                    linha[campo] = 'FERIADO' if feriado else 'ATESTADO'
                linha['obs'] = feriado or obs_abono
            else:
                linha['a_trabalhar'] = hms(previsto_dia)
                total['a_trabalhar'] += previsto_dia
                linha['obs'] = obs_abono
                if dia < hoje and previsto_dia > 0:
                    linha['trabalhadas'] = hms(0)
                    linha['nao_trab'] = hms(previsto_dia)
                    linha['obs'] = f'{obs_abono} *** FALTA'.strip()
                    total['nao_trab'] += previsto_dia
        else:
            previsto = 0 if (feriado or abono_total) else previsto_dia
            linha['a_trabalhar'] = hms(previsto)
            total['a_trabalhar'] += previsto

            trabalhado = None
            if 'entrada' in marcadas and 'saida' in marcadas:
                ent = para_segundos(marcadas['entrada'])
                sai = para_segundos(marcadas['saida'])
                if ent < sai:
                    # Desconta só a parte do almoço fixo que cai dentro do expediente
                    almoco = max(0, min(sai, para_segundos(ALMOCO_FIM)) - max(ent, para_segundos(ALMOCO_INICIO)))
                    trabalhado = (sai - ent) - almoco

            if trabalhado is None:
                linha['obs'] = '*** HORÁRIOS DIVERGENTES'
            else:
                linha['trabalhadas'] = hms(trabalhado)
                total['trabalhadas'] += trabalhado
                saldo = trabalhado - previsto
                if saldo > 0:
                    linha['extras'] = hms(saldo)
                    total['extras'] += saldo
                elif saldo < 0:
                    linha['nao_trab'] = hms(-saldo)
                    total['nao_trab'] += -saldo
                linha['obs'] = feriado or obs_abono

        linhas.append(linha)
        dia += timedelta(days=1)

    saldo = total['extras'] - total['nao_trab']
    totais = {
        'a_trabalhar': hms(total['a_trabalhar'], 3),
        'trabalhadas': hms(total['trabalhadas'], 3),
        'extras': hms(total['extras'], 3),
        'nao_trab': hms(total['nao_trab'], 3),
        'saldo': hms(abs(saldo), 3),
        'saldo_sinal': '+' if saldo > 0 else ('-' if saldo < 0 else ''),
    }

    return {
        'empregador': cfg['empregador'],
        'endereco': cfg['endereco'],
        'mes_referencia': f'{MESES[mes_num - 1]} / {ano}',
        'data_emissao': ultimo_dia.strftime('%d/%m/%Y'),
        'funcionario': {
            'codigo': usuario['matricula'] or usuario['id'],
            'nome': usuario['nome'].upper(),
            'cpf': usuario['cpf'] or '',
        },
        'linhas': linhas,
        'totais': totais,
    }

def get_local_ip():
    """Obter IP local da máquina"""
    import socket
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

if __name__ == '__main__':
    # Mudar para diretório do projeto
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Inicializar banco de dados
    init_database()
    
    # Iniciar servidor
    Handler = PontoElectronicoHandler
    
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    socketserver.ThreadingTCPServer.daemon_threads = True
    with socketserver.ThreadingTCPServer(("", PORT), Handler) as httpd:
        local_ip = get_local_ip()
        print('\n[INICIADO] Servidor rodando!')
        print('[ACESSO] Local: http://localhost:{}'.format(PORT))
        print('[ACESSO] WiFi: http://{}:{}'.format(local_ip, PORT))
        print('\n[LOGIN] Credenciais:')
        print('   Email: admin@ponto.local')
        print('   Senha: 123456')
        print('\n[INFO] Pressione Ctrl+C para parar o servidor\n')
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print('\n\n[PARADO] Servidor interrompido')
