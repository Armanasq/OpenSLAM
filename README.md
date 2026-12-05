# OpenSLAM

A local development prototype for integrating and evaluating SLAM algorithms. The repository combines dataset adapters, plugin and workflow execution, trajectory metrics, a FastAPI backend and a React interface. It is not a validated SLAM benchmark suite or a production multi-user service.

## Architecture

| Layer | Source |
|---|---|
| Dataset and trajectory handling | [core/dataset_loader.py](core/dataset_loader.py), [core/trajectory.py](core/trajectory.py), [core/format_converter.py](core/format_converter.py) |
| Evaluation | [core/alignment.py](core/alignment.py), [core/metrics.py](core/metrics.py), [core/statistical_analysis.py](core/statistical_analysis.py) |
| Execution | [core/plugin_manager.py](core/plugin_manager.py), [core/plugin_executor.py](core/plugin_executor.py), [core/workflow_executor.py](core/workflow_executor.py) |
| HTTP and WebSocket API | [backend/api/main.py](backend/api/main.py), launched by [run_backend.py](run_backend.py) |
| Frontend | [frontend/](frontend/) |
| Configuration and examples | [config/](config/), [plugins/](plugins/), [algorithms/](algorithms/) |

The API receives dataset and algorithm configurations, manages run state, and exposes evaluation and visualization results. The frontend consumes those API and WebSocket interfaces. Python, C++ and container wrappers are separate integration paths; the presence of a wrapper does not establish that the referenced upstream estimator is installed or working.

## Local development

Use Linux with Bash, Python 3, Node.js/npm, curl and util-linux setsid. The pinned Python dependencies are from the original environment; Python 3.10 or 3.11 is a reasonable starting point, not a verified compatibility matrix.

```sh
git clone https://github.com/Armanasq/OpenSLAM.git
cd OpenSLAM
./start_openslam.sh
```

The launcher installs the declared dependencies, checks that the required ports are free, starts the backend and frontend on loopback, and waits for HTTP readiness. A failed install or service startup is an error, not a successful launch. Existing services occupying ports 8007 or 3001 are not terminated by the launcher.

- Application: http://127.0.0.1:3001
- API schema: http://127.0.0.1:8007/docs
- Logs: logs/backend.log and logs/frontend.log

Stop the launcher with Ctrl-C. It terminates the process groups it started.

## Integrating an estimator

Begin with [plugins/example_slam](plugins/example_slam) and the [plugin development guide](docs/PLUGIN_DEVELOPMENT_GUIDE.md). Record the input sensor types, timestamp convention, calibration, required executable or model files, output trajectory format and failure behavior. Pin the upstream estimator revision. The wrappers under plugins/ include demonstration or mock implementations; validate each against a real dataset before reporting results.

For a comparison, use the same sequence, pose association, coordinate frames and alignment protocol for all methods. Keep failed or missing frames visible in the report. ATE and RPE implementations exist in the source; metric validity and algorithm coverage require independent testing.

## Development status and trust boundary

The development server is for a trusted local user. Dataset, configuration and plugin execution interfaces are not suitable for exposure to untrusted clients. Binding to loopback is not an authentication or sandboxing mechanism. Do not execute untrusted plugins or workflow files, and do not expose these ports publicly. Third-party dependencies and algorithm licences require their own review.

The historical design and implementation notes are retained under [docs/](docs/). A complete deployment, real-estimator integration matrix and benchmark reproduction are not established by this repository update.

[MIT licence](LICENSE) applies to the project's own code.
