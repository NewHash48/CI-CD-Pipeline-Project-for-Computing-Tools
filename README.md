# Study Planner CI/CD

Study Planner turns a time budget into 25-minute study sessions. The project uses Option A. Each branch push starts a GitHub Actions job that builds a custom Python image, deploys it with Terraform to the runner's local Docker engine, checks the running container over HTTP, and destroys the demonstration resources.

## GitHub deployment and Canvas report

1. Push the extracted files to a GitHub repository with Actions enabled. Put `app.py`, `main.tf`, and the hidden `.github` directory at the top level. A group can set the repository Actions variable `GROUP_MEMBERS` to everyone's first and last names before the push. It defaults to Nazmus Sakeeb.
2. Open **Actions → Build, deploy, and verify** and select the run marked **push**. The Terraform and Docker steps use the same Ubuntu runner and its Unix socket at `/var/run/docker.sock`. No self-hosted runner or cloud credentials are needed.
3. When the run is green, download **canvas-report** under **Artifacts**. Submit `CICD_Report.pdf` from that archive. It includes the repository and run links, commit, Terraform results, container status and HTTP evidence. The supporting text logs are in the same archive. Give the grader read access if the repository is private.

## Deploy and test on a Mac or Linux machine

Start Docker Desktop or Docker Engine. From this directory, run the following commands in one terminal with Terraform 1.5 or later in the 1.x series and Python 3.

```sh
export DOCKER_HOST="$(docker context inspect --format '{{.Endpoints.docker.Host}}')"
revision=$(git rev-parse HEAD 2>/dev/null || echo local)
docker build --build-arg "APP_REVISION=$revision" --tag study-planner:local .
export TF_VAR_image_id="$(docker image inspect --format '{{.Id}}' study-planner:local)"
terraform init
terraform apply -auto-approve
python3 scripts/verify.py "$(terraform output -raw app_url)" "$revision"
```

Open `http://127.0.0.1:8080/plan?minutes=70` to see the result. If port 8080 is busy, set `TF_VAR_host_port` to a free port before applying. Use `terraform output -raw app_url` to see the address. When finished, run `terraform destroy -auto-approve` in the same terminal.
