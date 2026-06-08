# PostgreSQL with pgvector
FROM pgvector/pgvector:pg16

# Set environment variables
ENV POSTGRES_USER=futures_kb
ENV POSTGRES_PASSWORD=futures_kb_password
ENV POSTGRES_DB=futures_kb

# Create user
RUN usermod -u 1000 postgres || true

# Create directory for data
RUN mkdir -p /var/lib/postgresql/data && chown -R postgres:postgres /var/lib/postgresql/data

# Expose port
EXPOSE 5432

# Initialize database
COPY init.sql /docker-entrypoint-initdb.d/init.sql

# Start PostgreSQL
CMD ["postgres", "-c", "shared_buffers=256MB", "-c", "max_connections=200"]