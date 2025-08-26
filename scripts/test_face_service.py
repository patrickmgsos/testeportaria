"""Script de teste para o microserviço face_service.

Uso: python scripts/test_face_service.py <path-to-image>

Envia a imagem para /recognize e imprime o resultado.
"""
import sys
import base64
import requests

if len(sys.argv) < 2:
    print('usage: python test_face_service.py <image> [service_url]')
    sys.exit(1)

imgpath = sys.argv[1]
service = sys.argv[2] if len(sys.argv) > 2 else 'http://localhost:5000'

with open(imgpath, 'rb') as f:
    data = f.read()
    b64 = 'data:image/jpeg;base64,' + base64.b64encode(data).decode()

res = requests.post(service.rstrip('/') + '/recognize', data={'image': b64})
print(res.status_code)
print(res.text)
