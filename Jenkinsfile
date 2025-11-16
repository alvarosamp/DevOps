pipeline {
  agent any

  // Parâmetros para controlar push/deploy sem editar o arquivo toda hora
  parameters {
    booleanParam(name: 'PUSH_TO_REGISTRY', defaultValue: false, description: 'Se true, faz push da imagem para o registry configurado')
    booleanParam(name: 'DEPLOY_TO_HOST', defaultValue: false, description: 'Se true, executa o container no host (requer acesso Docker no Jenkins)')
    string(name: 'DOCKERHUB_REPO', defaultValue: 'alvarocareli/edapipeline', description: 'Repo de destino (ex: user/repo)')
    string(name: 'CREDENTIALS_ID', defaultValue: 'dockerhub', description: 'Credentials ID no Jenkins para Docker (username/password or token)')
  }

  environment {
    WORKDIR = "${env.WORKSPACE}"
  }

  stages {
    stage('Checkout') {
      steps { checkout scm }
    }

    stage('Prepare') {
      steps {
        script {
          // Determina tag a partir do commit curto quando possível
          env.SHORT_COMMIT = sh(script: 'git rev-parse --short HEAD || echo ${BUILD_NUMBER}', returnStdout: true).trim()
          env.IMAGE_TAG = env.SHORT_COMMIT ?: (env.BUILD_NUMBER ?: 'latest')
          env.IMAGE = "${params.DOCKERHUB_REPO}:${env.IMAGE_TAG}"
          echo "Image will be: ${env.IMAGE}"
        }
      }
    }

    stage('Build') {
      steps {
        sh "docker build -t ${env.IMAGE} -f EDAPipeline/Dockerfile EDAPipeline"
      }
    }

    stage('Test / Run EDA') {
      steps {
        sh '''
          mkdir -p "${WORKSPACE}/artifacts"
          docker run --rm -v "${WORKSPACE}/artifacts:/artifacts" ${IMAGE}
        '''
      }
    }

    stage('Push to Registry') {
      when { expression { return params.PUSH_TO_REGISTRY } }
      steps {
        withCredentials([usernamePassword(credentialsId: params.CREDENTIALS_ID, usernameVariable: 'DOCKER_USER', passwordVariable: 'DOCKER_PASS')]) {
          sh '''
            echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
            docker push ${IMAGE}
          '''
        }
      }
    }

    stage('Deploy (run on host)') {
      when { expression { return params.DEPLOY_TO_HOST } }
      steps {
        // Assumes Jenkins can run docker (ex.: /var/run/docker.sock montado)
        sh '''
          # pasta onde você quer armazenar artefatos no host (ajuste se necessário)
          HOST_ARTIFACTS_DIR="/opt/edapipeline/artifacts"
          mkdir -p ${HOST_ARTIFACTS_DIR}
          docker pull ${IMAGE} || true
          docker rm -f edapipeline_service || true
          docker run --rm -d --name edapipeline_service \
            -v "${HOST_ARTIFACTS_DIR}:/artifacts" ${IMAGE} || true
        '''
      }
    }
  }

  post {
    always {
      archiveArtifacts artifacts: 'artifacts/**', fingerprint: true
    }
    success {
      echo "Pipeline succeeded for image ${env.IMAGE}"
    }
    failure {
      echo 'Pipeline failed — check logs.'
    }
  }
} 
