import grpc, os, uuid, argparse, structlog
from sentiric.video.v1 import gateway_pb2, gateway_pb2_grpc

def run_test():
    parser = argparse.ArgumentParser()
    parser.add_argument("--img", default="s3://sentiric/samples/face.png")
    parser.add_argument("--aud", default="s3://sentiric/samples/voice.wav")
    args = parser.parse_args()

    # Sertifika yolları (sentiric-certificates/certs altından)
    base = "../sentiric-certificates/certs"
    
    with open(f"{base}/ca.crt", "rb") as f: ca = f.read()
    with open(f"{base}/video-portrait-service-chain.crt", "rb") as f: cert = f.read()
    with open(f"{base}/video-portrait-service.key", "rb") as f: key = f.read()

    creds = grpc.ssl_channel_credentials(ca, key, cert)
    
    print(f"🚀 Sending mTLS request to Portrait Service...")
    
    with grpc.secure_channel("localhost:16161", creds) as channel:
        stub = gateway_pb2_grpc.VideoGatewayServiceStub(channel)
        trace_id = f"test-trace-{uuid.uuid4().hex[:6]}"
        
        try:
            resp = stub.SubmitPortraitJob(
                gateway_pb2.SubmitPortraitJobRequest(
                    tenant_id="test-tenant",
                    trace_id=trace_id,
                    image_uri=args.img,
                    audio_uri=args.aud,
                    expression="happy"
                ),
                metadata=[("x-trace-id", trace_id)]
            )
            print(f"✅ ACCEPTED | JobID: {resp.job_id}")
        except grpc.RpcError as e:
            print(f"❌ FAILED: {e.code()} - {e.details()}")

if __name__ == "__main__":
    run_test()