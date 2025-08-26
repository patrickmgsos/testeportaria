import os
import io
import base64
from flask import Flask, request, jsonify
from PIL import Image
import numpy as np
import face_recognition

DATA_DIR = '/data'
os.makedirs(DATA_DIR, exist_ok=True)

app = Flask(__name__)


def save_encoding(username, encoding):
    path = os.path.join(DATA_DIR, f"{username}.npy")
    np.save(path, encoding)


def load_encodings():
    encs = {}
    for fn in os.listdir(DATA_DIR):
        if fn.endswith('.npy'):
            user = fn[:-4]
            encs[user] = np.load(os.path.join(DATA_DIR, fn))
    return encs


@app.route('/register', methods=['POST'])
def register():
    # expects form-data: image (base64 or file) and username
    username = request.form.get('username') or request.args.get('username')
    img_b64 = request.form.get('image') or request.files.get('image')
    if not username or not img_b64:
        return jsonify({'status': 'error', 'message': 'username and image required'}), 400

    if hasattr(img_b64, 'read'):
        data = img_b64.read()
    else:
        header, encoded = img_b64.split(',', 1) if ',' in img_b64 else (None, img_b64)
        data = base64.b64decode(encoded)

    img = Image.open(io.BytesIO(data)).convert('RGB')
    arr = np.array(img)
    encs = face_recognition.face_encodings(arr)
    if not encs:
        return jsonify({'status': 'no_face'}), 400
    enc = encs[0]
    save_encoding(username, enc)
    return jsonify({'status': 'ok'})


@app.route('/recognize', methods=['POST'])
def recognize():
    # expects form-data: image (base64 or file), tolerance optional
    tol = float(request.form.get('tolerance') or request.args.get('tolerance') or 0.5)
    img_b64 = request.form.get('image') or request.files.get('image')
    if not img_b64:
        return jsonify({'status': 'error', 'message': 'image required'}), 400
    if hasattr(img_b64, 'read'):
        data = img_b64.read()
    else:
        header, encoded = img_b64.split(',', 1) if ',' in img_b64 else (None, img_b64)
        data = base64.b64decode(encoded)
    img = Image.open(io.BytesIO(data)).convert('RGB')
    arr = np.array(img)
    encs = face_recognition.face_encodings(arr)
    if not encs:
        return jsonify({'status': 'no_face'})
    unk = encs[0]
    known = load_encodings()
    for user, k in known.items():
        matches = face_recognition.compare_faces([k], unk, tolerance=tol)
        if matches[0]:
            return jsonify({'status': 'ok', 'user': user})
    return jsonify({'status': 'unrecognized'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
