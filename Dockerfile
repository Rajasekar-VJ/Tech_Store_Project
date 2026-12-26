FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask
COPY app.py index.html ./
EXPOSE 5000
CMD ["python3", "app.py"]
