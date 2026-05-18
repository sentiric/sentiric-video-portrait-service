import os

class Settings:
    APP_NAME = "Sentiric Portrait Animation Engine"
    APP_VERSION = "1.0.0"
    ENV = os.getenv("ENV", "production")
    DEVICE = os.getenv("VIDEO_SERVICE_DEVICE", "cuda")
    
    # LivePortrait veya benzeri model ID
    MODEL_ID = os.getenv("PORTRAIT_MODEL_ID", "KwaiVGI/LivePortrait")
    
    HTTP_PORT = int(os.getenv("PORTRAIT_SERVICE_HTTP_PORT", "16160"))
    GRPC_PORT = int(os.getenv("PORTRAIT_SERVICE_GRPC_PORT", "16161"))

    # mTLS
    GRPC_TLS_CA_PATH = os.getenv("GRPC_TLS_CA_PATH", "/sentiric-certificates/certs/ca.crt")
    CERT_PATH = os.getenv("PORTRAIT_SERVICE_CERT_PATH", "/sentiric-certificates/certs/video-portrait-service-chain.crt")
    KEY_PATH = os.getenv("PORTRAIT_SERVICE_KEY_PATH", "/sentiric-certificates/certs/video-portrait-service.key")

    # Storage & MQ
    S3_ENDPOINT = os.getenv("BUCKET_ENDPOINT_URL", "http://minio:9000")
    S3_ACCESS_KEY = os.getenv("BUCKET_ACCESS_KEY_ID", "sentiric")
    S3_SECRET_KEY = os.getenv("BUCKET_SECRET_ACCESS_KEY", "sentiric-secret-key")
    S3_BUCKET = os.getenv("BUCKET_NAME", "sentiric")
    RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://sentiric:sentiric_pass@rabbitmq:5672/%2f")

settings = Settings()