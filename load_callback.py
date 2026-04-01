import json

def onHTTPRequest(webServerDAT, request, response):
    response['statusCode'] = 200
    response['statusReason'] = 'OK'
    response['headers'] = {'Content-Type': 'application/json'}

    if request['method'] != 'POST' or request['uri'] != '/exec':
        response['statusCode'] = 404
        response['data'] = json.dumps({'error': 'Not found'})
        return response

    try:
        body = json.loads(request['data'])
        code = body.get('code', '')
    except Exception as e:
        response['statusCode'] = 400
        response['data'] = json.dumps({'error': str(e)})
        return response

    result_holder = []
    def respond(value):
        result_holder.append(value)

    try:
        exec(code, {'op': op, 'root': root, 'project': project,
                    'ui': ui, 'app': app, 'td': td, 'respond': respond})
        response['data'] = result_holder[-1] if result_holder else json.dumps({'ok': True})
    except Exception as e:
        response['statusCode'] = 500
        response['data'] = json.dumps({'error': str(e)})

    return response
