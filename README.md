# sentiric-video-portrait-service

Sentiric platformunun Asenkron Portre Animasyon ve Dudak Senkronizasyon (Lipsync) servisidir. gRPC (mTLS) üzerinden çalışır, S3/MinIO ve RabbitMQ entegrasyonuna sahiptir.

## ⚠️ Mimarive Engine Durumu (v1.0.0)

Şu anki sürümde altyapı (Docker, CUDA 12, S3, RMQ) kusursuz çalışmaktadır. Ancak AI Motoru olarak **LivePortrait (KlingTeam)** entegre edilmiştir.

**LivePortrait Hakkında Kritik Not:**
LivePortrait bir *Audio-Driven* (Ses güdümlü) model değil, *Video-Driven* (Video güdümlü) bir modeldir. 
Sözleşmedeki (`contracts`) `audio_uri` bağımlılığını kırmamak için, geçici bir çözüm (Wrapper) uygulanmıştır:
1. Sistem, `LivePortrait` reposundaki varsayılan bir gülümseme videosunu (`d0.mp4`) baz alarak resmi hareket ettirir.
2. Gönderilen `audio_uri` (ses dosyası) arka planda FFmpeg ile bu üretilen sessiz videoya yapıştırılır.

Yani mevcut durumda karakter **sese göre dudak oynatmaz**, sadece arka planda ses çalarken gülümser/kafa sallar.

## 🚀 Gelecek Vizyonu (Roadmap)
Bu servis gelecekte **Multi-Engine** mimarisine geçirilecektir:
1. **LivePortrait Engine:** Kamera/Video ile anlık Avatar kontrolü için korunacaktır.
2. **MuseTalk / SadTalker Engine:** Gerçek *Audio-to-Lip* (Sesten Dudağa) senkronizasyonu için entegre edilecektir. gRPC payload'ı bu iki motoru seçecek şekilde genişletilecektir.

## Çalıştırma
```bash
make dev-up
make dev-logs
```
