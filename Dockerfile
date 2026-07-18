FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN addgroup --system app && adduser --system --ingroup app app \
    && chown -R app:app /app \
    && chmod +x start.sh
USER app
ENV APP_ENV=production
EXPOSE 8000
CMD ["./start.sh"]
