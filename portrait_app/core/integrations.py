import boto3, aio_pika, structlog
from botocore.config import Config
from portrait_app.core.config import settings
from sentiric.event.v1 import event_pb2
from google.protobuf.timestamp_pb2 import Timestamp

logger = structlog.get_logger()

class S3Uploader:
    def __init__(self):
        self.client = boto3.client('s3', endpoint_url=settings.S3_ENDPOINT, 
            aws_access_key_id=settings.S3_ACCESS_KEY, aws_secret_access_key=settings.S3_SECRET_KEY, 
            config=Config(signature_version='s3v4'))
    
    def download_file(self, uri, local_path):
        bucket, key = uri.replace("s3://", "").split("/", 1)
        self.client.download_file(bucket, key, local_path)

    def upload_file(self, local_path, job_id, trace_id, tenant_id):
        obj_name = f"portraits/{tenant_id}/{job_id}.mp4"
        self.client.upload_file(local_path, settings.S3_BUCKET, obj_name)
        return f"s3://{settings.S3_BUCKET}/{obj_name}"

class RMQPublisher:
    async def publish_event(self, event_type, trace_id, tenant_id, job_id, success, result_uri="", error_message=""):
        try:
            conn = await aio_pika.connect_robust(settings.RABBITMQ_URL)
            async with conn:
                ch = await conn.channel()
                ex = await ch.declare_exchange("sentiric_events", aio_pika.ExchangeType.TOPIC, durable=True)
                ts = Timestamp()
                ts.GetCurrentTime()
                evt = event_pb2.MediaGenerationCompletedEvent(
                    event_type=event_type, trace_id=trace_id, job_id=job_id, tenant_id=tenant_id,
                    media_type="video_portrait", success=success, result_uri=result_uri,
                    error_message=error_message, timestamp=ts
                )
                await ex.publish(aio_pika.Message(body=evt.SerializeToString()), routing_key=event_type)
        except Exception as e:
            logger.error(f"RMQ Fail: {e}")