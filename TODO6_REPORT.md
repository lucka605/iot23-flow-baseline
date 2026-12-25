# TFSD 6 · Docker and CI/CD

**Luqman DEEB** · M1 CPS2 · MINES Saint-Étienne · 2026–2027  
[IoT-23 Flow Classification Baseline](https://github.com/lucka605/iot23-flow-baseline) · [Reviewed project snapshot](https://github.com/lucka605/iot23-flow-baseline/tree/bf818885f33159207f5413edbce2dbeef45f497f) · [Published documentation](https://lucka605.github.io/iot23-flow-baseline/)

## Deployment and verification

I extended my Python classification project with an HTTP demo and an Nginx reverse proxy. I chose the personal multi-container project option. The command-line evaluator remains available for labeled captures.

The following commands reproduce the Course 6 configuration even if the repository changes later. They require Git, Docker with Compose v2, internet access for the first build and an available port 8080.

```bash
git clone --branch master https://github.com/lucka605/iot23-flow-baseline.git
cd iot23-flow-baseline
git switch --detach bf818885f33159207f5413edbce2dbeef45f497f
docker compose up
```

In a second terminal in the same project directory, run the checks below once the application is healthy.

```bash
docker compose ps
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/demo
docker compose logs --tail 10 gateway app
docker compose down
```

The local demonstration showed a healthy Python container and a running Nginx gateway. Only the gateway published a host port. The health request returned `{"status":"ok"}`. The demo classified 500 synthetic flows, predicted 306 as malicious and returned 0.768 accuracy. This verifies the request path through both services. It does not measure performance on real IoT-23 captures.

## Evidence by grading criterion

| Criterion | Implementation and evidence |
| --- | --- |
| Multi-container application · 5 points | [Dockerfile](https://github.com/lucka605/iot23-flow-baseline/blob/bf818885f33159207f5413edbce2dbeef45f497f/Dockerfile) builds the API. [Compose](https://github.com/lucka605/iot23-flow-baseline/blob/bf818885f33159207f5413edbce2dbeef45f497f/docker-compose.yml) waits for its health check before starting [Nginx](https://github.com/lucka605/iot23-flow-baseline/blob/bf818885f33159207f5413edbce2dbeef45f497f/nginx.conf). See the [deployment commit](https://github.com/lucka605/iot23-flow-baseline/commit/7ca9e0d) and the reproduction steps above. |
| Build and matrix tests · 1 point | [CI run](https://github.com/lucka605/iot23-flow-baseline/actions/runs/51697249007) built the ZIP on Python 3.11, 3.12 and 3.13. Each JUnit report recorded 13 tests, zero failures, zero errors and zero skips. |
| Static analysis · 1 point | [Ruff job](https://github.com/lucka605/iot23-flow-baseline/actions/runs/51697249007/job/159809833961) checked both application modules and the tests using the repository’s [lint configuration](https://github.com/lucka605/iot23-flow-baseline/blob/bf818885f33159207f5413edbce2dbeef45f497f/pyproject.toml). |
| Release and changelog · 2 points | The [tag workflow](https://github.com/lucka605/iot23-flow-baseline/actions/runs/51697737273) published [v1.1.0](https://github.com/lucka605/iot23-flow-baseline/releases/tag/v1.1.0) after the checks passed. The release includes the application ZIP and three XML reports. Its notes match the [eight commits since v1.0.0](https://github.com/lucka605/iot23-flow-baseline/compare/v1.0.0...v1.1.0). |
| Documentation · 1 point | The [workflow](https://github.com/lucka605/iot23-flow-baseline/blob/bf818885f33159207f5413edbce2dbeef45f497f/.github/workflows/ci.yml) restricts deployment to pushes on `master`. The [successful deployment](https://github.com/lucka605/iot23-flow-baseline/actions/runs/51699944605) published [evaluate](https://lucka605.github.io/iot23-flow-baseline/evaluate.html) and [flow_api](https://lucka605.github.io/iot23-flow-baseline/flow_api.html) using pdoc. |

## Version history

The release and documentation demonstrate separate triggers. Tag `v1.1.0` identifies the packaged application. The Pages job was added later on `master`. The reviewed snapshot above includes both jobs. A regular push to `master` publishes documentation without creating a release.
