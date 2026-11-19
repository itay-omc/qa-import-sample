FROM python:3.13-alpine
WORKDIR /app
# pg8000 is pure Python: nothing to build on Alpine. scramp is pinned too: a newer one breaks pg8000 1.31.2 ("no attribute make_channel_binding").
RUN pip install --no-cache-dir pg8000==1.31.2 scramp==1.4.5
COPY app.py worker.py job.py ./
USER 10001
ENV PORT=8080
EXPOSE 8080
CMD ["python", "app.py"]
