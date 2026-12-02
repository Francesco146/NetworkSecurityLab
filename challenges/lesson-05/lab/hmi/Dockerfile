FROM python:3.11-slim
WORKDIR /app
COPY watch.py /app/watch.py
RUN pip install --no-cache-dir pymodbus==2.5.3
CMD ["python", "watch.py"]
