# only serves to create an API route that triggers descrambler.py

from flask import Flask, request, abort, jsonify
from functools import wraps
import ssl

from descrambler import descrambler, test

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain('./RunDashboard/keys/server.crt', './RunDashboard/keys/server.key', None)

def require_appkey(view_function):
    @wraps(view_function)
    def decorated_function(*args, **kwargs):
        with open("./RunDashboard/keys/api.key", "r") as apikey:
            key=apikey.read().replace('\n','')
        if request.headers.get('descrambler-key') and request.headers.get('descrambler-key') == key:
            return view_function(*args, **kwargs)
        else:
            abort(401)
    return decorated_function

app = Flask(__name__)

@app.route('/test', methods=["POST"])
@require_appkey
def test():
    data = request.get_json
    return test(data)

@app.route('/descramble', methods=["POST"])
@require_appkey
def descramble():
    data = request.get_json()
    descrambler(data)
    return "request went through"
    # return jsonify({'something': stuff})

@app.route('/')
def index():
    return 'Descrambler API is up'

# if __name__== '__main__':
#     app.run(debug=True, ssl_context=context)
if __name__ == '__main__':
    app.run(debug=False, host='localhost', port=5000, ssl_context=context)
