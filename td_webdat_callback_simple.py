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

	try:
		exec(code, {'op': op, 'root': root, 'project': project, 'ui': ui, 'app': app, 'td': td})
		response['data'] = json.dumps({'ok': True})
	except Exception as e:
		response['statusCode'] = 500
		response['data'] = json.dumps({'error': str(e)})

	return response
