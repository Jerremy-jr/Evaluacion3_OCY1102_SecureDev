pipeline {
    agent any

    environment {
        APP_NAME = "securedev-web"
        APP_PORT = "5000"
    }

    stages {
        stage('1. Construccion (Build)') {
            steps {
                echo 'Construyendo imagen Docker de SecureDev...'
                sh 'docker build -t ${APP_NAME}:latest .'
            }
        }

        stage('2. Pruebas SAST y Dependencias') {
            steps {
                echo 'Ejecutando analisis estatico de codigo (Bandit) y auditoria de dependencias...'
                sh '''
                    docker rm -f sast-scanner || true
                    docker create --name sast-scanner python:3.10-slim bash -c "
                        pip install -q bandit pip-audit &&
                        echo '=== REPORTE BANDIT (SAST) ===' &&
                        bandit -r /code/app.py &&
                        echo '=== REPORTE PIP-AUDIT ===' &&
                        pip-audit -r /code/requirements.txt
                    "
                    docker cp . sast-scanner:/code
                    docker start -a sast-scanner
                    docker rm -f sast-scanner || true
                '''
            }
        }

        stage('3. Despliegue (Deploy)') {
            steps {
                echo 'Desplegando aplicacion en contenedor Docker...'
                sh '''
                    docker rm -f ${APP_NAME} || true
                    docker run -d --name ${APP_NAME} -p ${APP_PORT}:5000 ${APP_NAME}:latest
                    sleep 5
                '''
            }
        }

        stage('4. Pruebas DAST (OWASP ZAP)') {
            steps {
                echo 'Ejecutando escaneo DAST rapido con OWASP ZAP...'
                sh '''
                    HOST_IP=$(hostname -I | awk '{print $1}')
                    docker run --rm -m 1g \
                        ghcr.io/zaproxy/zaproxy:stable zap-baseline.py \
                        -t http://${HOST_IP}:${APP_PORT} \
                        -m 1 || true
                '''
            }
        }
    }
}
