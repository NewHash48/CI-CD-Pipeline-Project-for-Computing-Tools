# Study Planner

Study Planner is a Python API that splits study time into 25-minute sessions. A request to `/plan?minutes=70` returns two full sessions and 20 minutes left.

## GitHub Actions

Push a commit and open **Actions → Study Planner CI**. The workflow builds the image, deploys it with Terraform to Docker on the GitHub-hosted Ubuntu runner, tests the API, and removes the container and network.

## Run locally

Start Docker. From the repository root, use Terraform 1.x (1.5 or later) and Python 3.

```sh
export DOCKER_HOST="$(docker context inspect --format '{{.Endpoints.docker.Host}}')"
revision=$(git rev-parse HEAD)
docker build --build-arg "APP_REVISION=$revision" --tag study-planner:local .
export TF_VAR_image_id="$(docker image inspect --format '{{.Id}}' study-planner:local)"
terraform init
terraform apply
python3 scripts/verify.py "$(terraform output -raw app_url)" "$revision"
```

When finished, run `terraform destroy` in the same terminal.
