# MinIO Object Storage
FROM minio/minio:latest

# Environment variables
ENV MINIO_ROOT_USER=minioadmin
ENV MINIO_ROOT_PASSWORD=minioadmin

# Data directory
ENV MINIO_VOLUMES=/data/{1...4}

# Expose ports
EXPOSE 9000 9001

# Health check
HEALTHCHECK --interval=30s --timeout=20s --start-period=30s --retries=3 \
  CMD mc ready local || exit 1

# Start MinIO server
CMD ["server", "/data", "--console-address", ":9001"]