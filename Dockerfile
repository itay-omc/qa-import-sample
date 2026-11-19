FROM python:3.13-alpine
WORKDIR /app
# pg8000 is pure Python: nothing to build on Alpine.
RUN pip install --no-cache-dir pg8000==1.31.2
COPY app.py worker.py job.py ./
USER 10001
ENV PORT=8080
EXPOSE 8080
CMD ["python", "app.py"]
