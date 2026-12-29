# Sidewalk Safety Monitoring

## English — technical overview

A Python/FastAPI portfolio demo of **stateful occupancy-event processing** in the context of sidewalk monitoring. The service accepts synthetic detection metadata, maintains runtime by camera, and creates a demo event when the upstream-observed duration exceeds a configured threshold.

### What this demonstrates

- Pydantic-validated detection messages, per-camera/track state and event deduplication.
- Configurable duration thresholds and cooldown windows.
- Frame-age health checks and an event history.
- A synthetic SVG snapshot to illustrate the concept without using real surveillance footage.

```mermaid
flowchart LR
    A[Synthetic detection data] --> B[FastAPI ingestion]
    B --> C[Camera and track runtime]
    C --> D[Threshold and cooldown rules]
    D --> E[Synthetic event history]
    C --> F[Runtime health]
    B --> G[Demo SVG endpoint]
```

**Scope and limitations:** this demo does not run an image detector, identify individuals, evaluate polygon membership or connect to live cameras. ROI configuration is represented, while the supplied elapsed time comes from the simulated upstream detection worker. State is in memory. No real people, customer data or production footage are needed.

### Try the demo

After following the setup below, open [local API documentation](http://127.0.0.1:8013/docs) and run:

```bash
curl -X POST http://127.0.0.1:8013/api/demo/sidewalk-dwell
curl http://127.0.0.1:8013/api/sidewalk/events
curl http://127.0.0.1:8013/api/system/health
```

The [local synthetic snapshot](http://127.0.0.1:8013/api/demo/sidewalk-camera/snapshot.svg) contains no real imagery.

Related: [Elevator analytics](https://github.com/Elineison/elevator-dwell-analytics) · [VMS health dashboard](https://github.com/Elineison/vms-ops-health-dashboard) · [Engineering portfolio](https://elineison.github.io/)

---

## Português — documentação técnica

Módulo FastAPI que representa monitoramento de permanência em calçadas usando câmeras, ROI e tracks de pessoas dentro de uma operação VMS.

## O Que Significa VMS Aqui

VMS significa Sistema de Gerenciamento de Vídeo: a camada que centraliza câmeras, DVRs/NVRs, streams ao vivo, gravações, eventos, alertas e integrações. Neste repositório, o VMS é a base operacional que fornece vídeo em tempo real e recebe eventos, runtime e health checks do módulo.

## O Que o Sistema Faz

- Recebe detecções sintéticas vindas de um worker de vídeo em tempo real conectado ao VMS.
- Mantém runtime por câmera com último frame, tracks ativos, ROI e cooldown.
- Gera evento quando uma pessoa permanece na ROI da calçada acima do limite configurado.
- Expõe snapshot SVG sintético para demonstrar a ideia de ROI e track sem usar imagem real.
- Expõe health check para identificar câmera sem frames recentes.

## Contexto Representado

- Câmeras em operação VMS com Intelbras.
- Worker de stream em tempo real alimentando o módulo de analytics.
- Integração entre detecção, runtime, eventos e suporte operacional.

## Endpoints

- `GET /` - página simples com links do módulo.
- `GET /api/sidewalk/cameras` - câmeras configuradas e runtime.
- `GET /api/sidewalk/cameras/{camera_id}/runtime` - runtime de uma câmera.
- `POST /api/sidewalk/cameras/{camera_id}/detections` - ingere uma detecção sintética.
- `POST /api/demo/sidewalk-dwell` - cria evento sintético de permanência.
- `GET /api/sidewalk/events` - lista eventos gerados.
- `GET /api/system/health` - saúde do módulo.
- `GET /api/demo/sidewalk-camera/snapshot.svg` - evidência visual sintética.

## Rodar Localmente

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8013
```

## Testar

```bash
curl http://127.0.0.1:8013/api/sidewalk/cameras
curl -X POST http://127.0.0.1:8013/api/demo/sidewalk-dwell
curl http://127.0.0.1:8013/api/sidewalk/events
curl http://127.0.0.1:8013/api/system/health
```

Abra no navegador:

```text
http://127.0.0.1:8013/api/demo/sidewalk-camera/snapshot.svg
```

## Escopo Público

Todos os dados são sintéticos. Não há imagens reais, gravações, IPs privados, credenciais, SDKs proprietários, nomes de clientes ou endpoints reais de alerta.

## Engineering verification / Verificação técnica

Run from the repository root in a Python 3.12 virtual environment (execute na raiz do repositório):

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Tests use synthetic inputs and do not require production credentials, external camera feeds or model downloads. / Os testes utilizam entradas sintéticas, sem credenciais de produção, câmeras externas ou download de modelos.

[Architecture decision record / Decisão de arquitetura (ADR)](docs/adr/0001-public-demo-boundaries.md)
