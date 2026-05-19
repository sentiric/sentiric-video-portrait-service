import grpc, asyncio, uuid, structlog
from concurrent import futures
from sentiric.video.v1 import gateway_pb2, gateway_pb2_grpc
from portrait_app.core.engine import portrait_engine
from portrait_app.core.config import settings

logger = structlog.get_logger()

class PortraitGatewayServicer(gateway_pb2_grpc.VideoGatewayServiceServicer):
    async def SubmitPortraitJob(self, request, context):
        metadata = dict(context.invocation_metadata())
        trace_id = request.trace_id or metadata.get("x-trace-id", str(uuid.uuid4()))
        tenant_id = request.tenant_id or metadata.get("x-tenant-id", "unknown")
        job_id = f"job-{uuid.uuid4().hex[:8]}"

        asyncio.create_task(portrait_engine.generate_portrait(
            image_uri=request.image_uri, audio_uri=request.audio_uri,
            job_id=job_id, trace_id=trace_id, tenant_id=tenant_id
        ))
        return gateway_pb2.SubmitPortraitJobResponse(accepted=True, job_id=job_id)

    async def SubmitVideoJob(self, request, context):
        return gateway_pb2.SubmitVideoJobResponse(accepted=False)

async def serve_grpc():
    server = grpc.aio.server(futures.ThreadPoolExecutor(max_workers=4))
    gateway_pb2_grpc.add_VideoGatewayServiceServicer_to_server(PortraitGatewayServicer(), server)
    with open(settings.KEY_PATH, "rb") as f: pk = f.read()
    with open(settings.CERT_PATH, "rb") as f: cert = f.read()
    with open(settings.GRPC_TLS_CA_PATH, "rb") as f: ca = f.read()
    creds = grpc.ssl_server_credentials([(pk, cert)], root_certificates=ca, require_client_auth=True)
    server.add_secure_port(f"[::]:{settings.GRPC_PORT}", creds)
    await server.start()
    await server.wait_for_termination()