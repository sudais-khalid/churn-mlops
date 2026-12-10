// The same pipeline written for Jenkins (for comparison only)
pipeline {
    agent any

    stages {
        stage('Install') {
            steps {
                sh 'python3 -m venv .venv'
                sh '.venv/bin/pip install -r requirements.txt'
            }
        }
        stage('Train') {
            steps {
                sh '.venv/bin/python -m src.make_dataset'
                sh '.venv/bin/dvc repro'
                sh '.venv/bin/python -m src.check_metrics'
            }
        }
        stage('Test') {
            steps {
                sh '.venv/bin/pytest -v'
            }
        }
        stage('Build image') {
            steps {
                sh "docker build -t churn-api:${env.BUILD_NUMBER} ."
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'reports/*.json', allowEmptyArchive: true
        }
    }
}
