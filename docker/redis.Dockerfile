# Redis Cache
FROM redis:7-alpine

# Install Redis Stack modules (optional, for search capabilities)
# RUN redis-stack-server

# Expose port
EXPOSE 6379

# Health check
HEALTHCHECK --interval=30s --timeout=20s --start-period=30s --retries=3 \
  CMD redis-cli ping || exit 1

# Start Redis
CMD ["redis-server", "--appendonly", "yes"]