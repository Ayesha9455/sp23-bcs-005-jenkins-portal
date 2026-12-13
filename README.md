# Assignment Submission Portal - Jenkins CI (sp23-bcs-005)

Flask assignment submission portal with automated tests, a Jenkins pipeline
(Controller + Agent in Docker) and a local report receiver.

## Project structure
- app.py - Flask application
- tests/ - automated tests (valid submission, missing registration number, invalid URL)
- receiver/receiver.py - local Flask report receiver (port 5001)
- generate_report.py - builds reports/report.json from the pytest results
- Jenkinsfile - Jenkins pipeline
- Dockerfile.agent - Jenkins agent image with Python

## Run the app and tests locally
    pip install -r requirements.txt
    python -m pytest -v

## 1. Start the report receiver (outside Docker)
    python receiver/receiver.py
It listens on 0.0.0.0:5001 and saves the last report to testreport.json.

## 2. Jenkins Controller (Docker)
    docker network create sp23-bcs-005-jenkins-network
    docker volume create sp23-bcs-005-jenkins-home
    docker volume create sp23-bcs-005-agent-workspace
    docker run -d --name sp23-bcs-005-jenkins-controller --network sp23-bcs-005-jenkins-network -p 8080:8080 -v sp23-bcs-005-jenkins-home:/var/jenkins_home --cpus=1.5 --memory=2g jenkins/jenkins:lts-jdk21
Open http://localhost:8080, finish the setup and install the suggested plugins.
Set the Built-In Node executors to 0 (Manage Jenkins > Nodes > Built-In Node > Configure).

## 3. Jenkins Agent (Docker)
Create a node named sp23-bcs-005-linux (Permanent Agent, 1 executor,
remote root /home/jenkins/agent, label sp23-bcs-005-linux, launch by
connecting to the controller, WebSocket). Copy its secret, then:

    docker build -f Dockerfile.agent -t sp23-bcs-005-agent-image .
    docker run -d --name sp23-bcs-005-jenkins-agent --network sp23-bcs-005-jenkins-network -v sp23-bcs-005-agent-workspace:/home/jenkins/agent --cpus=1 --memory=1g -e JENKINS_URL=http://sp23-bcs-005-jenkins-controller:8080 -e JENKINS_AGENT_NAME=sp23-bcs-005-linux -e JENKINS_SECRET=<SECRET> -e JENKINS_AGENT_WORKDIR=/home/jenkins/agent -e JENKINS_WEB_SOCKET=true sp23-bcs-005-agent-image

## 4. Pipeline job
Create a Pipeline job named sp23-bcs-005-assignment-pipeline using
"Pipeline script from SCM" (Git, this repository, branch */main,
script path Jenkinsfile). The Jenkinsfile enables SCM polling every 2 minutes.

## Pipeline stages
Checkout, Environment Check, Install Dependencies, Test, Generate Report,
Archive Artifacts, Send Report. A failing test marks the build FAILED, but
the report is still generated, archived and sent to
http://host.docker.internal:5001/report.

## Monitoring
    docker stats