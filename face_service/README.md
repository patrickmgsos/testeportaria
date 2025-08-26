Microserviço de reconhecimento facial (face-recognition/dlib).

Build:

    docker build -t face-service:latest .

Run (montando volume para armazenar encodings):

    docker run --rm -p 5000:5000 -v /path/to/local/data:/data face-service:latest

Endpoints:
- POST /register -> form-data: username, image (base64 dataURI ou arquivo)
- POST /recognize -> form-data: image (base64 or file), optional tolerance

Notas:
- Este serviço foi pensado para rodar em Linux (container). Evite instalar dlib em Windows diretamente.
