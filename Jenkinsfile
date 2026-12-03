pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build') {
            steps {
                sh 'docker build -t campus-notes .'
            }
        }

        stage('SAST - Semgrep') {
            steps {
                sh '''
                    docker run --rm -v "$PWD":/src -w /src semgrep/semgrep \
                      semgrep scan --config auto --json --output semgrep-report.json || true
                '''
                sh '''
                    docker run --rm -v "$PWD":/src -w /src semgrep/semgrep \
                      semgrep scan --config auto --severity ERROR --error
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: 'semgrep-report.json', allowEmptyArchive: true
                }
            }
        }
    }

    post {
        success { echo 'Pipeline passed: no high-severity SAST findings.' }
        failure { echo 'Pipeline failed: check the SAST stage / Semgrep report.' }
    }
}