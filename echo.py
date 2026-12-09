import json
from urllib.parse import parse_qs


def application(environ, start_response):
    status = '200 OK'
    try:
        get = parse_qs(environ.get('QUERY_STRING', ''), keep_blank_values=True, max_num_fields=1000)
        post = {}
        if environ['REQUEST_METHOD'] == 'POST':
            length = int(environ.get('CONTENT_LENGTH') or 0)
            if not 0 <= length <= 65536:
                status = '413 Payload Too Large'
                data = {'error': 'Тело запроса слишком большое'}
            else:
                body = environ['wsgi.input'].read(length).decode()
                post = parse_qs(body, keep_blank_values=True, max_num_fields=1000)
        if status == '200 OK':
            data = {'GET': get, 'POST': post}
    except ValueError:
        status = '400 Bad Request'
        data = {'error': 'Не удалось прочитать параметры'}
    body = json.dumps(data, ensure_ascii=False, indent=2).encode()
    start_response(status, [
        ('Content-Type', 'application/json; charset=utf-8'),
        ('Content-Length', str(len(body))),
    ])
    return [body]
