import requests
import sys

url = 'http://localhost:5000/recognize'
img = 'scripts/test_face.jpg'

with open(img, 'rb') as f:
    files = {'image': ('test_face.jpg', f, 'image/jpeg')}
    try:
        r = requests.post(url, files=files, timeout=10)
        print(r.status_code)
        print(r.text)
    except Exception as e:
        print('ERROR', e)
        sys.exit(2)
