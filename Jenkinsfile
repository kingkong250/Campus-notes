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
                bat 'docker build -t campus-notes .'
            }
        }

        stage('SAST - Semgrep') {
            steps {
                // 1) Generate a JSON report (never fails the build)
                bat 'docker run --rm -v "%WORKSPACE%:/src" -w /src semgrep/semgrep semgrep scan --config auto --json --output semgrep-report.json || exit /b 0'
                // 2) Quality gate: fail the build if any blocking finding exists
                bat 'docker run --rm -v "%WORKSPACE%:/src" -w /src semgrep/semgrep semgrep scan --config auto --severity ERROR --error'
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