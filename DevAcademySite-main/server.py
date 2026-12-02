"""Servidor da DevAcademy."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
from email.message import EmailMessage
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, unquote, parse_qs
import hashlib, hmac, json, mimetypes, secrets, time, re, os, smtplib, threading

ROOT = Path(__file__).resolve().parent
LOCAL_ORIGIN = 'http://127.0.0.1:8001'
RENDER_ORIGIN = 'https://devacademysite.onrender.com'


def load_local_environment():
    env_file = ROOT / '.env'
    if not env_file.is_file():
        return
    for line in env_file.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        name, value = line.split('=', 1)
        name, value = name.strip(), value.strip()
        if name != 'DATABASE_URL' and not name.startswith('DEVACADEMY_'):
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ('"', "'"):
            value = value[1:-1]
        os.environ.setdefault(name, value)


load_local_environment()

TRACKS = {'web': {'name': 'Desenvolvimento Web',
         'questions': [{'id': 'html-significado',
                        'pergunta': 'O que significa a sigla HTML?',
                        'alternativas': ['Linguagem de Marcação de Hipertexto',
                                         'Linguagem Moderna de Alta Tecnologia',
                                         'Nível de Hiperlink e Marcação de Texto',
                                         'Linguagem de Marcação de Ferramentas Domésticas'],
                        'respostaCorreta': 0,
                        'explicacao': 'HTML significa HyperText Markup Language, ou Linguagem de Marcação de '
                                      'Hipertexto. Ele organiza o conteúdo da página com elementos como '
                                      'títulos, parágrafos, imagens e links. Por exemplo: <h1>Dev '
                                      'Academy</h1> define um título principal.',
                        'module': 'html'},
                       {'id': 'html-titulo',
                        'module': 'html',
                        'pergunta': 'Qual tag representa o título principal de uma página?',
                        'alternativas': ['<p>', '<h1>', '<a>', '<img>'],
                        'respostaCorreta': 1,
                        'explicacao': 'A tag <h1> marca o título principal do conteúdo. Os títulos seguem '
                                      'uma hierarquia de <h1> a <h6>. Use essa hierarquia para organizar os '
                                      'assuntos, e não apenas para mudar o tamanho da letra.'},
                       {'id': 'html-paragrafo',
                        'module': 'html',
                        'pergunta': 'Como escrever o parágrafo “Estou aprendendo HTML” corretamente?',
                        'alternativas': ['<h1>Estou aprendendo HTML</h1>',
                                         '<img>Estou aprendendo HTML</img>',
                                         '<p>Estou aprendendo HTML</p>',
                                         '<a>Estou aprendendo HTML</a>'],
                        'respostaCorreta': 2,
                        'explicacao': '<p>Estou aprendendo HTML</p> cria um parágrafo. A abertura <p> indica '
                                      'onde ele começa e </p> onde termina. <h1> marca um título; <a> '
                                      'representa um link quando usado com href; <img> incorpora uma '
                                      'imagem.'},
                       {'id': 'html-link',
                        'module': 'html',
                        'pergunta': 'Qual exemplo cria um link para https://example.com?',
                        'alternativas': ['<a href="https://example.com">Visitar site</a>',
                                         '<p href="https://example.com">Visitar site</p>',
                                         '<img href="https://example.com">',
                                         '<a src="https://example.com">Visitar site</a>'],
                        'respostaCorreta': 0,
                        'explicacao': 'A tag <a> cria um link quando recebe o atributo href, que informa o '
                                      'destino. O texto entre <a> e </a> é o texto clicável. O atributo src '
                                      'é usado em elementos como <img> para indicar o recurso que será '
                                      'carregado.'},
                       {'id': 'html-imagem',
                        'module': 'html',
                        'pergunta': 'Em <img src="robo.png" alt="Mascote da DevAcademy">, qual é a função do '
                                    'atributo alt?',
                        'alternativas': ['Definir o tamanho da imagem',
                                         'Mudar a cor do fundo',
                                         'Informar o endereço do arquivo',
                                         'Fornecer uma alternativa textual à imagem'],
                        'respostaCorreta': 3,
                        'explicacao': 'alt fornece uma alternativa textual à imagem. Leitores de tela podem '
                                      'anunciá-la, e o navegador pode exibi-la quando a imagem não carrega. '
                                      'Para uma imagem apenas decorativa, use alt="". O atributo src indica '
                                      'o endereço do arquivo.'}]},
 'backend': {'name': 'Desenvolvimento Backend',
             'questions': [{'id': 'sql-1',
                            'pergunta': 'Qual estrutura SQL é usada para selecionar dados de uma tabela?',
                            'alternativas': ['UPDATE', 'INSERT INTO', 'SELECT', 'DELETE'],
                            'respostaCorreta': 2,
                            'explicacao': 'SELECT é o comando SQL usado para consultar dados em tabelas.',
                            'module': 'sql'},
                           {'id': 'sql-2',
                            'pergunta': 'Qual cláusula indica a tabela usada em uma consulta?',
                            'alternativas': ['WHERE', 'FROM', 'ORDER BY', 'GROUP BY'],
                            'respostaCorreta': 1,
                            'explicacao': 'FROM informa a tabela que contém os dados consultados.',
                            'module': 'sql'},
                           {'id': 'sql-3',
                            'pergunta': 'Qual cláusula filtra os registros de uma consulta?',
                            'alternativas': ['WHERE', 'FROM', 'SELECT', 'LIMIT'],
                            'respostaCorreta': 0,
                            'explicacao': 'WHERE define uma condição para incluir apenas os registros que atendem ao filtro.',
                            'module': 'sql'},
                           {'id': 'sql-4',
                            'pergunta': 'Qual consulta seleciona todas as colunas da tabela usuarios?',
                            'alternativas': ['SELECT users FROM *;', 'SELECT * FROM usuarios;', 'FROM usuarios SELECT *;', 'GET * FROM usuarios;'],
                            'respostaCorreta': 1,
                            'explicacao': 'O caractere * representa todas as colunas: SELECT * FROM usuarios.',
                            'module': 'sql'},
                           {'id': 'sql-5',
                            'pergunta': 'Qual cláusula organiza o resultado em uma ordem crescente ou decrescente?',
                            'alternativas': ['WHERE', 'ORDER BY', 'HAVING', 'JOIN'],
                            'respostaCorreta': 1,
                            'explicacao': 'ORDER BY ordena o resultado por uma ou mais colunas.',
                            'module': 'sql'},
                           {'id': 'sql-6',
                            'pergunta': 'Qual palavra-chave remove linhas duplicadas do resultado?',
                            'alternativas': ['UNIQUE', 'DISTINCT', 'GROUP', 'FILTER'],
                            'respostaCorreta': 1,
                            'explicacao': 'DISTINCT elimina valores repetidos no conjunto de resultados.',
                            'module': 'sql'},
                           {'id': 'sql-7',
                            'pergunta': 'Qual função conta a quantidade de registros em uma tabela?',
                            'alternativas': ['SUM()', 'AVG()', 'MAX()', 'COUNT()'],
                            'respostaCorreta': 3,
                            'explicacao': 'COUNT() conta registros ou linhas em uma consulta.',
                            'module': 'sql'},
                           {'id': 'sql-8',
                            'pergunta': 'Qual comando insere um novo registro em uma tabela?',
                            'alternativas': ['INSERT INTO', 'UPDATE', 'DELETE', 'ALTER TABLE'],
                            'respostaCorreta': 0,
                            'explicacao': 'INSERT INTO adiciona um novo registro em uma tabela.',
                            'module': 'sql'},
                           {'id': 'sql-9',
                            'pergunta': 'Qual comando altera dados já existentes em uma tabela?',
                            'alternativas': ['SELECT', 'INSERT INTO', 'UPDATE', 'CREATE TABLE'],
                            'respostaCorreta': 2,
                            'explicacao': 'UPDATE modifica valores de registros existentes.',
                            'module': 'sql'},
                           {'id': 'sql-10',
                            'pergunta': 'Qual comando remove registros de uma tabela?',
                            'alternativas': ['DELETE', 'DROP', 'TRUNCATE', 'REMOVE'],
                            'respostaCorreta': 0,
                            'explicacao': 'DELETE remove registros selecionados por uma condição.',
                            'module': 'sql'}]}}
MODULES = {'web': [{'id': 'html',
          'title': 'HTML: primeiros passos',
          'description': 'Estruture uma página com títulos, parágrafos, links e imagens.',
          'duration': 'Cerca de 5 minutos de leitura',
          'lesson': [{'title': '1. O que é HTML?',
                      'text': 'HTML significa Linguagem de Marcação de Hipertexto. Ele descreve a estrutura '
                              'e o significado do conteúdo de uma página. Pense em um texto organizado com '
                              'título, parágrafos, links e imagens. HTML estrutura esse conteúdo; CSS cuida '
                              'da aparência e JavaScript adiciona comportamentos.'},
                     {'title': '2. Conheça as tags',
                      'text': 'Uma tag é uma marca escrita entre os sinais < e >. Muitos elementos têm uma '
                              'tag de abertura, um conteúdo e uma tag de fechamento. Veja o parágrafo '
                              'abaixo: <p> abre, o texto é o conteúdo e </p> fecha.',
                      'code': '<p>Estou aprendendo HTML!</p>'},
                     {'title': '3. Uma página pequena e completa',
                      'text': '<!DOCTYPE html> declara um documento HTML moderno. <html> envolve o '
                              'documento; lang="pt-BR" informa o idioma. <head> reúne informações como '
                              'codificação e título da aba. <body> contém o conteúdo mostrado na página.',
                      'code': '<!DOCTYPE html>\n'
                              '<html lang="pt-BR">\n'
                              '  <head>\n'
                              '    <meta charset="UTF-8">\n'
                              '    <title>Minha primeira página</title>\n'
                              '  </head>\n'
                              '  <body>\n'
                              '    <h1>Minha jornada na programação</h1>\n'
                              '    <p>Hoje comecei a aprender HTML.</p>\n'
                              '    <a href="https://example.com">Visitar site</a>\n'
                              '  </body>\n'
                              '</html>',
                      'preview': True},
                     {'title': '4. As tags que você vai praticar',
                      'text': '<h1> marca o título principal. <p> marca um parágrafo. <a href="..."> cria um '
                              'link: href indica o destino. <img src="..." alt="..."> incorpora uma imagem: '
                              'src indica o arquivo e alt fornece uma alternativa textual. <img> é um '
                              'elemento vazio, sem tag de fechamento.',
                      'code': '<h1>Meu título principal</h1>\n'
                              '<p>Meu primeiro parágrafo.</p>\n'
                              '<a href="https://example.com">Visitar site</a>\n'
                              '<img src="robo.png" alt="Mascote da DevAcademy">'},
                     {'title': '5. Um cuidado com acessibilidade',
                      'text': 'Uma imagem que informa algo deve ter um texto alternativo adequado ao '
                              'contexto. Uma imagem apenas decorativa pode usar alt="". Organize os títulos '
                              'de <h1> a <h6> em uma hierarquia que faça sentido. Isso ajuda as pessoas a '
                              'entender e navegar pelo conteúdo.'},
                     {'title': 'Sua vez de praticar',
                      'text': 'Você vai responder cinco perguntas sobre HTML, títulos, parágrafos, links e '
                              'imagens. Cada acerto em uma pergunta nova vale 20% do módulo. Se errar, leia '
                              'a explicação; ao terminar, revise as perguntas pendentes. Você pode consultar '
                              'a aula novamente a qualquer momento.'}]}],
 'backend': [{'id': 'sql',
              'title': 'SQL: primeira consulta',
              'description': 'Conheça SELECT e consulte informações de uma tabela.',
              'duration': 'Cerca de 2 minutos de leitura · 10 exercícios',
              'lesson': [{'title': 'Como consultar dados?',
                          'text': 'SQL é uma linguagem usada para trabalhar com dados em bancos relacionais. '
                                  'SELECT consulta informações, INSERT INTO insere registros, UPDATE altera '
                                  'dados e DELETE remove registros.'},
                         {'title': 'Sua primeira consulta',
                          'text': 'O exemplo busca o nome de todos os registros da tabela estudantes. SELECT '
                                  'indica as colunas desejadas e FROM indica a tabela.',
                          'code': 'SELECT nome FROM estudantes;'}]}]}


def connect():
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        raise RuntimeError('Configure DATABASE_URL no arquivo .env ou nas variáveis do servidor.')
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError as error:
        raise RuntimeError('Instale as dependências listadas em requirements.txt.') from error
    connection = psycopg.connect(
        database_url,
        connect_timeout=10,
        prepare_threshold=None,
        row_factory=dict_row,
        sslmode='require'
    )
    return PostgresConnection(connection)


class PostgresConnection:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, statement, parameters=()):
        return self.connection.execute(statement.replace('?', '%s'), parameters)

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def __enter__(self):
        self.connection.__enter__()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return self.connection.__exit__(exc_type, exc_value, traceback)


ALLOWED_TRACKS = ('', 'Desenvolvimento Web', 'Desenvolvimento Backend', 'Full Stack')
ALLOWED_LEVELS = ('', 'Iniciante do zero', 'Já conheço o básico', 'Intermediário', 'Avançado')
ALLOWED_AVATARS = ('robo-azul', 'mascote', 'codigo-web', 'banco-sql', 'terminal', 'foguete')


def normalize_cpf(value):
    """Remove caracteres não numéricos de um CPF."""
    return re.sub(r'\D', '', value or '')


def valid_cpf(digits):
    """Valida os 11 dígitos e dígitos verificadores de um CPF brasileiro."""
    if len(digits) != 11 or len(set(digits)) == 1:
        return False
    for limit in (9, 10):
        total = sum(int(digits[i]) * (limit + 1 - i) for i in range(limit))
        expected = (total * 10) % 11
        if expected == 10:
            expected = 0
        if int(digits[limit]) != expected:
            return False
    return True


def initialize():
    with connect() as db:
        schema = '''CREATE TABLE IF NOT EXISTS users (
        id BIGSERIAL PRIMARY KEY, email TEXT UNIQUE NOT NULL, name TEXT NOT NULL,
        password TEXT NOT NULL, recovery TEXT NOT NULL, track TEXT NOT NULL DEFAULT '',
        birth_date DATE, cpf TEXT NOT NULL DEFAULT '', experience_level TEXT NOT NULL DEFAULT '',
        avatar TEXT NOT NULL DEFAULT 'robo-azul');
        CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id BIGINT, expires DOUBLE PRECISION);
        CREATE TABLE IF NOT EXISTS attempts (ip TEXT, stamp DOUBLE PRECISION);
        CREATE TABLE IF NOT EXISTS progress (user_id BIGINT, track TEXT, question_id TEXT,
        PRIMARY KEY(user_id, track, question_id));
        CREATE TABLE IF NOT EXISTS module_learning (user_id BIGINT, track TEXT, module_id TEXT,
        started_at DOUBLE PRECISION NOT NULL, lesson_read INTEGER NOT NULL DEFAULT 0,
        editor_completed INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, track, module_id));
        CREATE TABLE IF NOT EXISTS course_modules (user_id BIGINT, track TEXT,
        module_number INTEGER, pdf_opened INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(user_id, track, module_number));
        CREATE TABLE IF NOT EXISTS achievements (user_id BIGINT, achievement_id TEXT,
        unlocked_at DOUBLE PRECISION NOT NULL,
        PRIMARY KEY(user_id, achievement_id));'''
        for statement in schema.split(';'):
            if statement.strip():
                db.execute(statement)
        db.execute('ALTER TABLE users ADD COLUMN IF NOT EXISTS birth_date DATE')
        db.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS cpf TEXT NOT NULL DEFAULT ''")
        db.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS experience_level TEXT NOT NULL DEFAULT ''")
        db.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS avatar TEXT NOT NULL DEFAULT 'robo-azul'")
        columns = {
            row['column_name']
            for row in db.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = current_schema() AND table_name = 'module_learning'"
            )
        }
        if 'editor_completed' not in columns:
            db.execute('ALTER TABLE module_learning ADD COLUMN editor_completed INTEGER NOT NULL DEFAULT 0')


_INITIALIZED = False
_INIT_LOCK = threading.Lock()


def ensure_initialized():
    """Garante que o schema do banco seja criado uma vez por processo."""
    global _INITIALIZED
    if _INITIALIZED:
        return
    with _INIT_LOCK:
        if _INITIALIZED:
            return
        initialize()
        _INITIALIZED = True


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def password_hash(value, salt=None):
    salt = salt or secrets.token_hex(16)
    result = hashlib.scrypt(value.encode(), salt=bytes.fromhex(salt), n=16384, r=8, p=1).hex()
    return salt + ':' + result


def valid_password(value, saved):
    return hmac.compare_digest(password_hash(value, saved.split(':')[0]), saved)


def public(user):
    return {
        'name': user['name'],
        'email': user['email'],
        'track': user['track'],
        'avatar': user.get('avatar') or 'robo-azul',
        'experience_level': user.get('experience_level') or ''
    }


def sync_achievements(db, user, web_course, backend_course):
    """Calcula, persiste novos desbloqueios e retorna as conquistas do aluno."""
    web_pdfs = sum(1 for module in web_course['modules'] if module['pdf_opened'])
    any_pdf = web_pdfs > 0 or backend_course['pdf_opened']
    any_editor = web_course['editor_completed'] or backend_course['editor_completed']
    web_done = web_course['completed'] == web_course['total']
    backend_done = backend_course['completed'] == backend_course['total']
    profile_complete = bool(
        user['name'] and user['name'] != 'Estudante'
        and user['track']
        and user.get('experience_level')
        and user.get('avatar')
    )
    definitions = [
        ('first-pdf', 'Primeiro Passo', 'Abriu seu primeiro material de estudo em PDF.', 'book',
         any_pdf, '1/1' if any_pdf else '0/1'),
        ('first-editor', 'Mão na Massa', 'Concluiu uma prática guiada no editor de código.', 'code',
         any_editor, '1/1' if any_editor else '0/1'),
        ('html-quiz', 'Mestre do HTML', 'Acertou todas as 5 questões do quiz de HTML.', 'html',
         web_course['quiz_completed'], f"{web_course['quiz_completed_count']}/{web_course['quiz_total']}"),
        ('web-track', 'Explorador Web', 'Completou todas as 8 atividades do curso de HTML.', 'globe',
         web_done, f"{web_course['completed']}/{web_course['total']}"),
        ('sql-quiz', 'Consultor SQL', 'Acertou todas as 10 questões do quiz de SQL.', 'database',
         backend_course['quiz_completed'], f"{backend_course['quiz_completed_count']}/{backend_course['quiz_total']}"),
        ('backend-track', 'Especialista Backend', 'Completou todas as 4 atividades do curso de SQL.', 'server',
         backend_done, f"{backend_course['completed']}/{backend_course['total']}"),
        ('profile-complete', 'Identidade Dev', 'Personalizou nome, trilha, nível atual e avatar no perfil.', 'user',
         profile_complete, 'Completo' if profile_complete else 'Pendente'),
        ('fullstack', 'Dev Full Stack', 'Concluiu as trilhas Web e Backend disponíveis.', 'trophy',
         web_done and backend_done, f"{int(web_done) + int(backend_done)}/2")
    ]
    saved = {
        row['achievement_id']: row['unlocked_at']
        for row in db.execute('SELECT achievement_id, unlocked_at FROM achievements WHERE user_id=?', (user['id'],))
    }
    now = time.time()
    items = []
    for achievement_id, title, description, icon, unlocked, progress_label in definitions:
        unlocked_at = saved.get(achievement_id)
        if unlocked and unlocked_at is None:
            db.execute(
                'INSERT INTO achievements (user_id, achievement_id, unlocked_at) VALUES (?,?,?) '
                'ON CONFLICT(user_id, achievement_id) DO NOTHING',
                (user['id'], achievement_id, now)
            )
            unlocked_at = now
        items.append({
            'id': achievement_id,
            'title': title,
            'description': description,
            'icon': icon,
            'unlocked': bool(unlocked or unlocked_at is not None),
            'unlocked_at': unlocked_at,
            'progress': progress_label
        })
    return {
        'items': items,
        'unlocked_count': sum(1 for item in items if item['unlocked']),
        'total_count': len(items)
    }


def profile_payload(db, user):
    """Monta os dados completos do perfil, progresso nas trilhas e conquistas."""
    birth_date = user['birth_date']
    web_course = course_progress(db, user['id'], 'web')
    backend_course = backend_course_progress(db, user['id'])
    return {
        'name': user['name'],
        'email': user['email'],
        'track': user['track'],
        'birth_date': birth_date.isoformat() if birth_date else '',
        'cpf': user.get('cpf') or '',
        'experience_level': user.get('experience_level') or '',
        'avatar': user.get('avatar') or 'robo-azul',
        'progress': {
            'web': web_course,
            'backend': backend_course
        },
        'achievements': sync_achievements(db, user, web_course, backend_course)
    }


def recovery_email_settings():
    host = os.environ.get('DEVACADEMY_SMTP_HOST', '').strip()
    sender = os.environ.get('DEVACADEMY_SMTP_FROM', '').strip()
    username = os.environ.get('DEVACADEMY_SMTP_USERNAME', '').strip()
    password = os.environ.get('DEVACADEMY_SMTP_PASSWORD', '')
    try:
        port = int(os.environ.get('DEVACADEMY_SMTP_PORT', '587'))
    except ValueError as error:
        raise ValueError('Porta SMTP inválida.') from error
    if not host or not sender or not 1 <= port <= 65535:
        raise ValueError('Configuração SMTP incompleta.')
    if bool(username) != bool(password):
        raise ValueError('Credenciais SMTP incompletas.')
    return {'host': host, 'port': port, 'sender': sender, 'username': username, 'password': password}


def send_recovery_code(email, code, settings):
    message = EmailMessage()
    message['From'] = settings['sender']
    message['To'] = email
    message['Subject'] = 'Código para recuperar sua senha - DevAcademy'
    message.set_content(
        'Use este código na página de recuperação de senha da DevAcademy:\n\n'
        f'{code}\n\n'
        'Se você não solicitou esta mensagem, ignore-a.'
    )
    if settings['port'] == 465:
        smtp_class = smtplib.SMTP_SSL
    else:
        smtp_class = smtplib.SMTP
    with smtp_class(settings['host'], settings['port'], timeout=10) as smtp:
        if settings['port'] != 465:
            smtp.starttls()
        if settings['username']:
            smtp.login(settings['username'], settings['password'])
        smtp.send_message(message)


def module_questions(track, module_id):
    return [q for q in TRACKS[track]['questions'] if q['module'] == module_id]


def completion(completed, total, started=False):
    percent = round(completed * 100 / total) if total else 0
    status = 'completed' if total and completed == total else 'in_progress' if started or completed else 'not_started'
    return {'completed': completed, 'total': total, 'percent': percent, 'status': status}


def module_progress(db, user_id, track, module_id):
    ids = {q['id'] for q in module_questions(track, module_id)}
    saved = {row['question_id'] for row in db.execute('SELECT question_id FROM progress WHERE user_id=? AND track=?', (user_id, track))}
    state = db.execute('SELECT lesson_read, editor_completed FROM module_learning WHERE user_id=? AND track=? AND module_id=?', (user_id, track, module_id)).fetchone()
    result = completion(len(ids & saved), len(ids), state is not None)
    result['lesson_read'] = bool(state and state['lesson_read'])
    result['quiz_completed'] = result['status'] == 'completed'
    result['editor_completed'] = bool(state and state['editor_completed'])
    return result


def course_progress(db, user_id, track):
    modules = []
    for number in range(1, 7):
        state = db.execute(
            'SELECT pdf_opened FROM course_modules WHERE user_id=? AND track=? AND module_number=?',
            (user_id, track, number)
        ).fetchone()
        modules.append({'number': number, 'pdf_opened': bool(state and state['pdf_opened'])})
    html_progress = module_progress(db, user_id, 'web', 'html') if track == 'web' else None
    pdfs_opened = sum(module['pdf_opened'] for module in modules)
    quiz_completed = bool(html_progress and html_progress['quiz_completed'])
    editor_completed = bool(html_progress and html_progress['editor_completed'])
    completed = pdfs_opened + int(quiz_completed) + int(editor_completed)
    return {
        'completed': completed,
        'total': 8,
        'percent': round(completed * 100 / 8),
        'modules': modules,
        'quiz_completed': quiz_completed,
        'quiz_completed_count': html_progress['completed'] if html_progress else 0,
        'quiz_total': html_progress['total'] if html_progress else 0,
        'editor_completed': editor_completed
    }


def backend_course_progress(db, user_id):
    modules = []
    for number in (1, 2):
        state = db.execute(
            'SELECT pdf_opened FROM course_modules WHERE user_id=? AND track=? AND module_number=?',
            (user_id, 'backend', number)
        ).fetchone()
        modules.append({'number': number, 'pdf_opened': bool(state and state['pdf_opened'])})
    learning = module_progress(db, user_id, 'backend', 'sql')
    pdfs_opened = sum(module['pdf_opened'] for module in modules)
    completed = pdfs_opened + int(learning['quiz_completed']) + int(learning['editor_completed'])
    return {
        'completed': completed,
        'total': 4,
        'percent': round(completed * 100 / 4),
        'pdf_opened': pdfs_opened > 0,
        'modules': modules,
        'quiz_completed': learning['quiz_completed'],
        'quiz_completed_count': learning['completed'],
        'quiz_total': learning['total'],
        'editor_completed': learning['editor_completed']
    }


def track_progress(db, user_id, track):
    modules = [{k: m[k] for k in ('id', 'title', 'description', 'duration')} | {'progress': module_progress(db, user_id, track, m['id'])} for m in MODULES[track]]
    result = completion(sum(m['progress']['completed'] for m in modules), sum(m['progress']['total'] for m in modules), any(m['progress']['status'] != 'not_started' for m in modules))
    result['modules'] = modules
    if track == 'web':
        result['course_progress'] = course_progress(db, user_id, track)
    return result


def allowed_cors_origins():
    origins = {LOCAL_ORIGIN, 'http://localhost:8001', RENDER_ORIGIN}
    extra = os.environ.get('DEVACADEMY_FRONTEND_ORIGINS', '')
    for item in extra.split(','):
        cleaned = item.strip().rstrip('/')
        if cleaned:
            origins.add(cleaned)
    return origins


class Handler(BaseHTTPRequestHandler):
    def is_local_request(self):
        host = self.request_host()
        return host in ('127.0.0.1:8001', 'localhost:8001')

    def cors_origin(self):
        origin = (self.headers.get('Origin') or '').strip().rstrip('/')
        if not origin:
            return None
        if origin in allowed_cors_origins():
            return origin
        parsed = urlsplit(origin)
        if parsed.scheme == 'https' and parsed.netloc.endswith('.vercel.app'):
            return origin
        return None

    def reply(self, status, body, content='application/json; charset=utf-8', cookie=None, location=None):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', content)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'SAMEORIGIN')
        self.send_header('Referrer-Policy', 'strict-origin-when-cross-origin')
        cors_origin = self.cors_origin()
        if cors_origin:
            self.send_header('Access-Control-Allow-Origin', cors_origin)
            self.send_header('Access-Control-Allow-Credentials', 'true')
            self.send_header('Vary', 'Origin')
        if cookie:
            self.send_header('Set-Cookie', cookie)
        if location:
            self.send_header('Location', location)
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        cors_origin = self.cors_origin()
        if not cors_origin and not self.allowed_host():
            return self.reply(403, {'error': 'Endereço não permitido.'})
        self.send_response(204)
        self.send_header('Content-Length', '0')
        if cors_origin:
            self.send_header('Access-Control-Allow-Origin', cors_origin)
            self.send_header('Access-Control-Allow-Credentials', 'true')
            self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers', 'Content-Type')
            self.send_header('Vary', 'Origin')
        self.end_headers()

    def session_token(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get('Cookie', ''))
        except Exception:
            return None
        token = cookie.get('devacademy_session')
        return token.value if token else None

    def user(self):
        token = self.session_token()
        if not token:
            return None
        with connect() as db:
            return db.execute(
                'SELECT users.* FROM users JOIN sessions ON users.id=sessions.user_id WHERE token=? AND expires>?',
                (digest(token), time.time())
            ).fetchone()

    def request_host(self):
        raw = self.headers.get('X-Forwarded-Host') or self.headers.get('Host') or ''
        return raw.split(',')[0].strip().lower()

    def client_ip(self):
        forwarded = (self.headers.get('X-Forwarded-For') or '').split(',')[0].strip()
        if forwarded:
            return forwarded
        return self.client_address[0] if self.client_address else 'unknown'

    def allowed_host(self):
        host = self.request_host()
        if not host:
            return False
        allowed = {'127.0.0.1:8001', 'localhost:8001', 'devacademysite.onrender.com'}
        allowed.update(
            value.strip().lower()
            for value in os.environ.get('DEVACADEMY_ALLOWED_HOSTS', '').split(',')
            if value.strip()
        )
        for env_name in ('VERCEL_URL', 'VERCEL_BRANCH_URL', 'VERCEL_PROJECT_PRODUCTION_URL', 'RENDER_EXTERNAL_HOSTNAME'):
            value = os.environ.get(env_name, '').strip().lower()
            if value:
                allowed.add(value)
        if host in allowed:
            return True
        if host.endswith('.onrender.com'):
            return True
        return os.environ.get('VERCEL') == '1' and host.endswith('.vercel.app')

    def allowed_origin(self):
        origin_header = (self.headers.get('Origin') or '').strip()
        if not origin_header:
            return True
        origin = urlsplit(origin_header)
        cleaned = f'{origin.scheme.lower()}://{origin.netloc.lower()}'.rstrip('/')
        if cleaned in allowed_cors_origins():
            return True
        if origin.scheme.lower() == 'https' and origin.netloc.lower().endswith('.vercel.app'):
            return True
        return origin.netloc.lower() == self.request_host()

    def session_cookie(self, token, max_age):
        if self.is_local_request():
            return f'devacademy_session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={max_age}'
        return f'devacademy_session={token}; HttpOnly; SameSite=None; Secure; Path=/; Max-Age={max_age}'

    def do_GET(self):
        if not self.allowed_host():
            return self.reply(403, {'error': 'Endereço não permitido.'})
        path = unquote(urlsplit(self.path).path)
        canonical_path = path.lower()
        if path != canonical_path and canonical_path in ('/home/home.html', '/home/profile.html', '/home/profile.js'):
            return self.reply(302, b'', location=canonical_path)
        if path.startswith('/api/') or path in ('/home/profile.html', '/home/profile.js'):
            ensure_initialized()
        if path == '/api/course-progress':
            user = self.user()
            track = parse_qs(urlsplit(self.path).query).get('track', ['web'])[0]
            if track not in ('web', 'backend'):
                return self.reply(400, {'error': 'Trilha inválida.'})
            if not user:
                if track == 'backend':
                    return self.reply(200, {'course_progress': {
                        'completed': 0, 'total': 4, 'percent': 0,
                        'pdf_opened': False,
                        'modules': [{'number': 1, 'pdf_opened': False}, {'number': 2, 'pdf_opened': False}],
                        'quiz_completed': False, 'quiz_completed_count': 0,
                        'quiz_total': 10, 'editor_completed': False
                    }})
                return self.reply(200, {'course_progress': {
                    'completed': 0, 'total': 8, 'percent': 0,
                    'modules': [{'number': number, 'pdf_opened': False} for number in range(1, 7)],
                    'quiz_completed': False, 'quiz_completed_count': 0, 'quiz_total': 5,
                    'editor_completed': False
                }})
            with connect() as db:
                progress = backend_course_progress(db, user['id']) if track == 'backend' else course_progress(db, user['id'], track)
                return self.reply(200, {'course_progress': progress})
        if path in ('/api/progress', '/api/quiz'):
            user = self.user()
            if path == '/api/progress' and not user:
                return self.reply(200, {'tracks': {}})
            with connect() as db:
                if path == '/api/progress':
                    return self.reply(200, {'tracks': {key: track_progress(db, user['id'], key) for key in TRACKS}})
                track = parse_qs(urlsplit(self.path).query).get('track', [''])[0]
                if track not in TRACKS:
                    return self.reply(400, {'error': 'Selecione uma trilha válida.'})
                module_id = parse_qs(urlsplit(self.path).query).get('module', [''])[0]
                module = next((m for m in MODULES[track] if m['id'] == module_id), None)
                if module_id and not module:
                    return self.reply(400, {'error': 'Módulo inválido.'})
                item = TRACKS[track]
                selected = module_questions(track, module_id) if module else item['questions']
                questions = [{k: q[k] for k in ('id', 'pergunta', 'alternativas', 'module')} for q in selected]
                saved = {row['question_id'] for row in db.execute('SELECT question_id FROM progress WHERE user_id=? AND track=?', (user['id'], track))} if user else set()
                return self.reply(200, {
                    'name': item['name'],
                    'questions': questions,
                    'completed_ids': [q['id'] for q in selected if q['id'] in saved],
                    'module': module,
                    'module_progress': module_progress(db, user['id'], track, module_id) if (module and user) else None,
                    'progress': track_progress(db, user['id'], track) if user else None,
                    'course_progress': course_progress(db, user['id'], track) if (user and track == 'web') else None
                })
        if path == '/api/session':
            user = self.user()
            return self.reply(200, {'user': public(user) if user else None})
        if path == '/api/profile':
            user = self.user()
            if not user:
                return self.reply(401, {'error': 'Entre novamente para continuar.'})
            with connect() as db:
                return self.reply(200, profile_payload(db, user))
        if path in ('/', '/index.html'):
            return self.reply(302, b'', location='/dev.telas/dev.login/login.html')
        allowed = {'/home/home.html', '/home/home.css', '/home/home.js', '/home/auth.js',
                   '/home/profile.html', '/home/profile.js', '/Quiz/quiz.teste.html',
                   '/Quiz/quiz.teste.js', '/Quiz/quiz.teste.css',
                   '/dev.telas/dev.criarConta/criarConta.html',
                   '/dev.telas/dev.criarConta/criarConta.js',
                   '/dev.telas/dev.criarConta/criarConta-Tela1.css',
                   '/dev.telas/dev.login/login.html',
                   '/dev.telas/dev.login/login.js',
                   '/dev.telas/dev.login/recuperar-senha.html',
                   '/dev.telas/dev.login/recuperar-senha.js',
                   '/dev.telas/dev.login/login-Tela2.css',
                   '/dev.telas/dev.img/mascote.png',
                   '/telas dos cursos/cursos.html',
                   '/telas dos cursos/cursos-catalogo.css',
                   '/telas dos cursos/curso-backend.html',
                   '/telas dos cursos/curso-backend.js',
                   '/telas dos cursos/modulo-fundamentos-bd.pdf',
                   '/telas dos cursos/modulo-sql.pdf',
                   '/telas dos cursos/curso-html.html', '/telas dos cursos/curso-html.js',
                   '/telas dos cursos/home.css', '/telas dos cursos/base-curso.css',
                   '/telas dos cursos/pagina-curso.css',
                   '/telas dos cursos/Robô Azul Claro Edição.png'}
        allowed.update(f'/telas dos cursos/modulo-{number}.pdf' for number in range(1, 7))
        image = (path.startswith('/img/') or path.startswith('/telas dos cursos/')) and Path(path).suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg')
        if path not in allowed and not image:
            return self.reply(404, {'error': 'Página não encontrada.'})
        if path in ('/home/profile.html', '/home/profile.js') and not self.user():
            return self.reply(302, b'', location='/home/home.html')
        file = (ROOT / path.lstrip('/')).resolve()
        if not file.is_relative_to(ROOT) or not file.is_file():
            return self.reply(404, {'error': 'Arquivo não encontrado.'})
        content = mimetypes.guess_type(str(file))[0] or 'application/octet-stream'
        return self.reply(200, file.read_bytes(), content)

    def do_POST(self):
        if not self.allowed_host() or not self.allowed_origin():
            return self.reply(403, {'error': 'Origem não permitida pelo servidor.'})
        ensure_initialized()
        if self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
            return self.reply(415, {'error': 'Formato inválido.'})
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= 8192:
                raise ValueError()
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or any(not isinstance(v, str) for v in data.values()):
                raise ValueError()
        except (ValueError, UnicodeError):
            return self.reply(400, {'error': 'Dados inválidos.'})
        path = urlsplit(self.path).path
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        send_recovery_path = '/api/send-recovery-code'
        if path in ('/api/login', '/api/register', '/api/recover', send_recovery_path):
            client_ip = self.client_ip()
            with connect() as db:
                db.execute('DELETE FROM attempts WHERE stamp<?', (time.time() - 300,))
                count = db.execute('SELECT count(*) AS attempts FROM attempts WHERE ip=?', (client_ip,)).fetchone()['attempts']
                if count >= 20:
                    return self.reply(429, {'error': 'Muitas tentativas. Aguarde cinco minutos.'})
                db.execute('INSERT INTO attempts VALUES (?,?)', (client_ip, time.time()))
            if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email) or len(email) > 254:
                return self.reply(400, {'error': 'Informe um e-mail válido.'})
            if path != send_recovery_path and not 8 <= len(password) <= 128:
                return self.reply(400, {'error': 'A senha deve ter entre 8 e 128 caracteres.'})
        with connect() as db:
            if path == send_recovery_path:
                try:
                    mail_settings = recovery_email_settings()
                except ValueError as error:
                    print(f'Envio de recuperação indisponível: {error}', flush=True)
                    return self.reply(503, {'error': 'O envio de e-mail não está configurado no servidor.'})
                user = db.execute('SELECT id FROM users WHERE email=?', (email,)).fetchone()
                if user:
                    recovery = secrets.token_hex(16)
                    db.execute('UPDATE users SET recovery=? WHERE id=?', (digest(recovery), user['id']))
                    try:
                        send_recovery_code(email, recovery, mail_settings)
                    except (smtplib.SMTPException, OSError, ValueError) as error:
                        db.rollback()
                        print(f'Falha no envio do código de recuperação: {type(error).__name__}', flush=True)
                        return self.reply(503, {'error': 'Não foi possível enviar o código. Tente novamente mais tarde.'})
                    db.commit()
                return self.reply(200, {'message': 'Se o e-mail estiver cadastrado, enviaremos um código de recuperação.'})
            if path == '/api/course-progress':
                user = self.user()
                if not user:
                    return self.reply(401, {'error': 'Entre para sincronizar seu progresso.'})
                track, module = data.get('track', ''), data.get('module', '')
                phase = data.get('phase', '')
                if track not in ('web', 'backend'):
                    return self.reply(400, {'error': 'Trilha inválida.'})
                module_id = 'html' if track == 'web' else 'sql'
                if phase == 'pdf_opened':
                    allowed_modules = [str(number) for number in range(1, 7)] if track == 'web' else ['1', '2']
                    if module not in allowed_modules:
                        return self.reply(400, {'error': 'Módulo inválido.'})
                    db.execute('INSERT INTO course_modules (user_id,track,module_number,pdf_opened) VALUES (?,?,?,1) ON CONFLICT(user_id,track,module_number) DO UPDATE SET pdf_opened=1',
                               (user['id'], track, int(module)))
                elif phase == 'editor_completed':
                    if module != '1':
                        return self.reply(400, {'error': 'Módulo inválido.'})
                    db.execute('INSERT INTO module_learning (user_id,track,module_id,started_at) VALUES (?,?,?,?) ON CONFLICT(user_id,track,module_id) DO NOTHING',
                               (user['id'], track, module_id, time.time()))
                    db.execute('UPDATE module_learning SET editor_completed=1 WHERE user_id=? AND track=? AND module_id=?',
                               (user['id'], track, module_id))
                else:
                    return self.reply(400, {'error': 'Etapa inválida.'})
                db.commit()
                progress = backend_course_progress(db, user['id']) if track == 'backend' else course_progress(db, user['id'], track)
                return self.reply(200, {
                    'course_progress': progress,
                    'module_progress': module_progress(db, user['id'], track, module_id)
                })
            if path == '/api/module':
                user = self.user()
                if not user:
                    return self.reply(401, {'error': 'Entre novamente para continuar.'})
                track, module_id = data.get('track', ''), data.get('module', '')
                if track not in MODULES or not any(m['id'] == module_id for m in MODULES[track]):
                    return self.reply(400, {'error': 'Módulo inválido.'})
                phase = data.get('phase', 'start')
                if phase not in ('start', 'read'):
                    return self.reply(400, {'error': 'Etapa inválida.'})
                db.execute('INSERT INTO module_learning (user_id,track,module_id,started_at) VALUES (?,?,?,?) ON CONFLICT(user_id,track,module_id) DO NOTHING', (user['id'], track, module_id, time.time()))
                if phase == 'read':
                    db.execute('UPDATE module_learning SET lesson_read=1 WHERE user_id=? AND track=? AND module_id=?', (user['id'], track, module_id))
                db.commit()
                return self.reply(200, {'module_progress': module_progress(db, user['id'], track, module_id)})
            if path == '/api/answer':
                user = self.user()
                if not user:
                    return self.reply(401, {'error': 'Entre novamente para continuar.'})
                track = data.get('track', '')
                if track not in TRACKS:
                    return self.reply(400, {'error': 'Trilha inválida.'})
                question = next((q for q in TRACKS[track]['questions'] if q['id'] == data.get('question')), None)
                answer = data.get('answer', '')
                if not question or answer not in [str(i) for i in range(len(question['alternativas']))]:
                    return self.reply(400, {'error': 'Resposta inválida.'})
                correct = int(answer) == question['respostaCorreta']
                if correct:
                    db.execute('INSERT INTO progress (user_id,track,question_id) VALUES (?,?,?) ON CONFLICT(user_id,track,question_id) DO NOTHING', (user['id'], track, question['id']))
                db.commit()
                return self.reply(200, {
                    'correct': correct,
                    'correctIndex': question['respostaCorreta'],
                    'explanation': question['explicacao'],
                    'progress': track_progress(db, user['id'], track),
                    'module_progress': module_progress(db, user['id'], track, question['module']),
                    'course_progress': course_progress(db, user['id'], track) if track == 'web' else None
                })
            if path == '/api/register':
                if data.get('password_confirmation') != password:
                    return self.reply(400, {'error': 'As senhas não coincidem.'})
                recovery = secrets.token_hex(16)
                result = db.execute('INSERT INTO users (email,name,password,recovery) VALUES (?,?,?,?) ON CONFLICT(email) DO NOTHING', (email, 'Estudante', password_hash(password), digest(recovery)))
                if result.rowcount == 0:
                    return self.reply(409, {'error': 'Este e-mail já possui cadastro. Entre ou recupere seu acesso.'})
                return self.reply(201, {'recovery': recovery})
            if path == '/api/login':
                user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
                if not user or not valid_password(password, user['password']):
                    return self.reply(401, {'error': 'E-mail ou senha incorretos.'})
                token = secrets.token_urlsafe(32)
                db.execute('DELETE FROM sessions WHERE expires<?', (time.time(),))
                db.execute('INSERT INTO sessions VALUES (?,?,?)', (digest(token), user['id'], time.time() + 8 * 3600))
                db.commit()
                return self.reply(200, {'user': public(user)}, cookie=self.session_cookie(token, 28800))
            if path == '/api/recover':
                user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
                code = data.get('code', '').strip().lower()
                if not user or not hmac.compare_digest(digest(code), user['recovery']):
                    return self.reply(400, {'error': 'E-mail ou código de recuperação incorretos.'})
                recovery = secrets.token_hex(16)
                db.execute('UPDATE users SET password=?, recovery=? WHERE id=?', (password_hash(password), digest(recovery), user['id']))
                db.execute('DELETE FROM sessions WHERE user_id=?', (user['id'],))
                return self.reply(200, {'recovery': recovery})
            if path == '/api/logout':
                cookie = SimpleCookie(self.headers.get('Cookie', ''))
                if cookie.get('devacademy_session'):
                    db.execute('DELETE FROM sessions WHERE token=?', (digest(cookie['devacademy_session'].value),))
                return self.reply(200, {'ok': True}, cookie=self.session_cookie('', 0))
            if path == '/api/profile':
                user = self.user()
                if not user:
                    return self.reply(401, {'error': 'Entre novamente para continuar.'})
                name = data.get('name', '').strip()
                track = data.get('track', '')
                experience_level = data.get('experience_level', '')
                avatar = data.get('avatar', '') or (user.get('avatar') or 'robo-azul')
                if not 2 <= len(name) <= 80 or track not in ALLOWED_TRACKS:
                    return self.reply(400, {'error': 'Confira o nome e a trilha.'})
                if experience_level not in ALLOWED_LEVELS:
                    return self.reply(400, {'error': 'Selecione um nível atual válido.'})
                if avatar not in ALLOWED_AVATARS:
                    return self.reply(400, {'error': 'Selecione um avatar válido.'})
                cpf_raw = data.get('cpf', '').strip()
                cpf = normalize_cpf(cpf_raw)
                if cpf_raw and not valid_cpf(cpf):
                    return self.reply(400, {'error': 'Informe um CPF válido.'})
                birth_date_value = data.get('birth_date', '').strip()
                saved_birth_date = user['birth_date']
                if saved_birth_date:
                    if birth_date_value and birth_date_value != saved_birth_date.isoformat():
                        return self.reply(400, {'error': 'A data de nascimento não pode ser alterada.'})
                    birth_date = saved_birth_date
                elif birth_date_value:
                    try:
                        birth_date = date.fromisoformat(birth_date_value)
                    except ValueError:
                        return self.reply(400, {'error': 'Informe uma data de nascimento válida.'})
                    if birth_date.isoformat() != birth_date_value or birth_date > date.today():
                        return self.reply(400, {'error': 'Informe uma data de nascimento válida.'})
                else:
                    birth_date = None
                result = db.execute(
                    'UPDATE users SET name=?,track=?,birth_date=?,cpf=?,experience_level=?,avatar=? '
                    'WHERE id=? AND birth_date IS NOT DISTINCT FROM ?',
                    (name, track, birth_date, cpf, experience_level, avatar, user['id'], saved_birth_date)
                )
                if result.rowcount == 0:
                    return self.reply(409, {'error': 'A data de nascimento não pode ser alterada.'})
                updated = db.execute('SELECT * FROM users WHERE id=?', (user['id'],)).fetchone()
                return self.reply(200, {'ok': True, **profile_payload(db, updated)})
            if path == '/api/change-password':
                user = self.user()
                if not user:
                    return self.reply(401, {'error': 'Entre novamente para continuar.'})
                current_password = data.get('current_password', '')
                new_password = data.get('new_password', '')
                confirm_password = data.get('confirm_password', '')
                if not current_password or not valid_password(current_password, user['password']):
                    return self.reply(401, {'error': 'A senha atual está incorreta.'})
                if not 8 <= len(new_password) <= 128:
                    return self.reply(400, {'error': 'A nova senha deve ter entre 8 e 128 caracteres.'})
                if new_password != confirm_password:
                    return self.reply(400, {'error': 'A confirmação da nova senha não coincide.'})
                if new_password == current_password:
                    return self.reply(400, {'error': 'A nova senha deve ser diferente da senha atual.'})
                db.execute('UPDATE users SET password=? WHERE id=?', (password_hash(new_password), user['id']))
                current_token = self.session_token()
                if current_token:
                    db.execute('DELETE FROM sessions WHERE user_id=? AND token<>?', (user['id'], digest(current_token)))
                return self.reply(200, {'ok': True, 'message': 'Senha alterada com sucesso.'})
        return self.reply(404, {'error': 'Recurso não encontrado.'})


if __name__ == '__main__':
    ensure_initialized()
    port = int(os.environ.get('PORT', '8001'))
    host = '0.0.0.0' if os.environ.get('RENDER') or os.environ.get('PORT') else '127.0.0.1'
    base_url = RENDER_ORIGIN if os.environ.get('RENDER') else f'http://{host}:{port}'
    print('DevAcademy: ' + base_url + '/dev.telas/dev.login/login.html', flush=True)
    if host == '127.0.0.1':
        print('Deixe este terminal aberto. Para encerrar: Ctrl+C.', flush=True)
    try:
        ThreadingHTTPServer((host, port), Handler).serve_forever()
    except KeyboardInterrupt:
        print('\nServidor encerrado.')