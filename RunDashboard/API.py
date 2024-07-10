# only serves to create an API route that triggers descrambler.py

from flask import Flask, request, abort
from functools import wraps
import ssl
import logging
import os

# configuring logging
logging.basicConfig(level=logging.INFO)

from descrambler import descrambler

context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
certificatekey = os.environ.get("RP_DASHBOARD_KEY")
certificate = os.environ.get("RP_DASHBOARD_CERT")
keypath = os.environ.get("DESCRAMBLER_KEY")

context.load_cert_chain(certificate, certificatekey, None)

def require_appkey(view_function):
    @wraps(view_function)
    def decorated_function(*args, **kwargs):
        with open(keypath, "r") as apikey:
            key=apikey.read().replace('\n','')
        if request.headers.get('descrambler-key') and request.headers.get('descrambler-key') == key:
            return view_function(*args, **kwargs)
        else:
            abort(401)
    return decorated_function

app = Flask(__name__)

@app.route('/descramble', methods=["POST"])
@require_appkey
def descramble():
    data = request.get_json()
    output = descrambler(data)
    logging.info(output)
    return output

@app.route('/')
def index():
    return 'Descrambler API is up'

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000, ssl_context=context)
