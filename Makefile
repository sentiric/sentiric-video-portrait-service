.PHONY: setup clean dev-up dev-down dev-logs test

VENV = .venv
UV = uv

setup:
	@echo "🚀 Setting up Portrait environment..."
	$(UV) venv $(VENV)
	$(VENV)/bin/pip install -r requirements.txt

dev-up:
	docker compose up --build -d

dev-down:
	docker compose down -v

dev-logs:
	docker compose logs -f video-portrait-service

setup-test:
	uv venv
	uv pip install grpcio 
	uv pip install sentiric-contracts-py git+https://github.com/sentiric/sentiric-contracts.git@v1.26.0

test:
	@. $(VENV)/bin/activate && python test_client.py --image_uri "s3://sentiric/images/valid_face.png" --audio_uri "s3://sentiric/voice/valid_speech.wav"