.PHONY: dev-up dev-down dev-logs

dev-up:
	docker compose up --build -d

dev-down:
	docker compose down -v

dev-logs:
	docker compose logs -f video-portrait-service

setup-test:
	uv venv
	uv pip install grpcio structlog
	uv pip install sentiric-contracts-py git+https://github.com/sentiric/sentiric-contracts.git@v1.26.0

test:
	.venv/bin/python test_client.py --img "s3://sentiric/images/valid_face.png" --aud "s3://sentiric/voice/valid_speech.wav"