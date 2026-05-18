# test_client.py
import grpc
import os
import uuid
import time
import argparse
from sentiric.video.v1 import gateway_pb2, gateway_pb2_grpc

def run_test():
    parser = argparse.ArgumentParser(description="Sentiric Portrait Animation Test")
    parser.add_argument("--image_uri", type=str, required=True, help="S3'teki resim yolu (örn: s3://sentiric/images/valid_face.png)")
    parser.add_argument("--audio_uri", type=str, required=True, help="S3'teki ses yolu (örn: s3://sentiric/voice/valid_speech.wav)")
    args = parser.parse_args()

    # --- mTLS SERTİFİKALARI ---
    base_cert_dir = "../sentiric-certificates/certs"
    try:
        with open(os.path.join(base_cert_dir, "ca.crt"), "rb") as f: ca_cert = f.read()
        with open(os.path.join(base_cert_dir, "video-portrait-service-chain.crt"), "rb") as f: client_cert = f.read()
        with open(os.path.join(base_cert_dir, "video-portrait-service.key"), "rb") as f: client_key = f.read()
    except FileNotFoundError:
        print(f"❌ Sertifikalar bulunamadı! {base_cert_dir} dizinini kontrol edin.")
        return

    creds = grpc.ssl_channel_credentials(ca_cert, client_key, client_cert)
    
    print("🎭 Portrait Animation Talebi Gönderiliyor...")
    print(f"🖼️ Image: {args.image_uri}")
    print(f"🔊 Audio: {args.audio_uri}")
    print("-" * 50)

    # Portrait Servisi Portu: 16161
    with grpc.secure_channel("localhost:16161", creds) as channel:
        stub = gateway_pb2_grpc.VideoGatewayServiceStub(channel)
        
        trace_id = str(uuid.uuid4())
        
        try:
            response = stub.SubmitPortraitJob(gateway_pb2.SubmitPortraitJobRequest(
                tenant_id="test-tenant-portrait",
                trace_id=trace_id,
                image_uri=args.image_uri,
                audio_uri=args.audio_uri,
                expression="happy"
            ))
            
            if response.accepted:
                print(f"✅ İŞ KABUL EDİLDİ | Job ID: {response.job_id}")
                print(f"🔍 Takip için loglara bakın (Trace ID: {trace_id})")
            else:
                print("❌ İŞ REDDEDİLDİ")
                
        except grpc.RpcError as e:
            print(f"🚨 gRPC HATASI: {e.code()} - {e.details()}")

if __name__ == "__main__":
    run_test()