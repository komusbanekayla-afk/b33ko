FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY agent ./agent
COPY catalog ./catalog
COPY plugins ./plugins
COPY main.py .
RUN mkdir -p /app/data /app/workspace && useradd -m -u 10001 hark && chown -R hark:hark /app
USER hark
EXPOSE 8787
CMD ["python", "main.py", "--serve"]
