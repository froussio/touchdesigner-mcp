# Paste this entire script into your Web Server DAT's Callbacks DAT.
# (Right-click the Web Server DAT → Edit Callbacks)

import json

def onHTTPRequest(webServerDAT, request, response):
    response['statusCode'] = 200
    response['statusReason'] = 'OK'
    response['headers'] = {'Content-Type': 'application/json'}

    if request['method'] != 'POST' or request['uri'] != '/exec':
        response['statusCode'] = 404
        response['data'] = json.dumps({'error': 'Only POST /exec is supported'})
        return response

    try:
        body = json.loads(request['data'])
        code = body.get('code', '')
    except Exception as e:
        response['statusCode'] = 400
        response['data'] = json.dumps({'error': f'Bad JSON: {e}'})
        return response

    # respond() lets executed code send a value back
    result_holder = []
    def respond(value):
        result_holder.append(value)

    try:
        exec_globals = {
            'op': op,
            'root': root,
            'project': project,
            'ui': ui,
            'app': app,
            'td': td,
            'respond': respond,
        }
        exec(code, exec_globals)
        if result_holder:
            response['data'] = result_holder[-1]
        else:
            response['data'] = json.dumps({'ok': True})
    except Exception as e:
        response['statusCode'] = 500
        response['data'] = json.dumps({'error': str(e), 'type': type(e).__name__})

    return response
