pipeline {
    agent { label 'sp23-bcs-005-linux' }
    triggers { pollSCM('H/2 * * * *') }
    stages {
        stage('Checkout') { steps { checkout scm } }
        stage('Environment Check') {
            steps {
                echo "Job: ${env.JOB_NAME}, Build: ${env.BUILD_NUMBER}, Agent: ${env.NODE_NAME}"
                sh 'rm -rf reports && mkdir reports'
            }
        }
        stage('Install Dependencies') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh 'python3 -m venv .venv && .venv/bin/pip install -r requirements.txt'
                }
            }
        }
        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '.venv/bin/python -m pytest -v --junitxml=reports/results.xml'
                }
            }
        }
        stage('Generate Report') { steps { sh 'python3 generate_report.py' } }
        stage('Archive Artifacts') { steps { archiveArtifacts artifacts: 'reports/*' } }
        stage('Send Report') {
            steps {
                sh 'curl -f -X POST -H "Content-Type: application/json" --data-binary @reports/report.json http://host.docker.internal:5001/report'
            }
        }
    }
}