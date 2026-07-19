// Jenkinsfile
//
// Build -> test -> dockerize -> deploy pipeline for the DiscoveryOS
// Streamlit app. Adjust IMAGE_NAME, the registry credentials ID, and the
// deploy stage's docker run command to match your actual host/registry.

pipeline {
    agent any

    environment {
        IMAGE_NAME = "discoveryos-streamlit"
        IMAGE_TAG  = "${env.BUILD_NUMBER}"
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Sanity Check') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python -m py_compile streamlit_app.py agent.py ingest.py
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ."
            }
        }

        // Uncomment and configure once you have a registry + credentials set up in Jenkins.
        // stage('Push Docker Image') {
        //     steps {
        //         withCredentials([usernamePassword(credentialsId: 'docker-hub-creds',
        //                                            usernameVariable: 'DOCKER_USER',
        //                                            passwordVariable: 'DOCKER_PASS')]) {
        //             sh 'echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin'
        //             sh "docker push ${IMAGE_NAME}:${IMAGE_TAG}"
        //             sh "docker push ${IMAGE_NAME}:latest"
        //         }
        //     }
        // }

        stage('Deploy') {
            steps {
                withCredentials([string(credentialsId: 'discoveryos-anthropic-key', variable: 'ANTHROPIC_API_KEY')]) {
                    sh '''
                        docker stop discoveryos-streamlit || true
                        docker rm discoveryos-streamlit || true
                        docker run -d \
                          --name discoveryos-streamlit \
                          -e ANTHROPIC_API_KEY=$ANTHROPIC_API_KEY \
                          -p 8501:8501 \
                          -v discoveryos_qdrant_data:/app/qdrant_data \
                          -v discoveryos_uploads:/app/uploads \
                          ${IMAGE_NAME}:latest
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker image prune -f || true'
        }
        failure {
            echo 'Build failed -- check the Sanity Check and Build stages above.'
        }
    }
}
