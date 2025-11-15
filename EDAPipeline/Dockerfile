###############################################
# Stage: jenkins (Servidor Jenkins em container)
# Build específico deste estágio:
#   docker build -f EDAPipeline/Dockerfile --target jenkins -t jenkins-ci:latest EDAPipeline
# Execução sugerida (no host):
#   mkdir -p jenkins_home
#   docker run -d --name jenkins \
#     -u root \
#     -p 8080:8080 -p 50000:50000 \
#     -v "$(pwd)/jenkins_home:/var/jenkins_home" \
#     -v /var/run/docker.sock:/var/run/docker.sock \
#     jenkins-ci:latest
FROM jenkins/jenkins:lts AS jenkins
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends docker.io git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && usermod -aG docker jenkins || true
USER jenkins
EXPOSE 8080 50000

###############################################
# Stage: app (Aplicação EDA)
# Este é o padrão (release final) — mantém a imagem leve de execução.
FROM python:3.11-slim AS app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Copia apenas o requirements primeiro para aproveitar cache do Docker
COPY requirements.txt /app/requirements.txt

# Instala dependências. Adiciona build-essential temporariamente caso alguma
# dependência precise compilar rodas nativas, e remove depois para manter a imagem leve.
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential gcc libpq-dev \
    && python -m pip install --upgrade pip \
    && pip install --no-cache-dir -r /app/requirements.txt \
    && apt-get purge -y --auto-remove build-essential gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia o restante do código
COPY . /app

# Diretório onde os artefatos serão montados/gerados pelo pipeline
VOLUME ["/artifacts"]

# Comando default — pode ser sobrescrito no docker run
# Atenção: quando o build é feito com contexto na pasta EDAPipeline, o arquivo eda.py
# fica diretamente em /app. Por isso, chamamos "eda.py" sem o prefixo da pasta.
CMD ["python", "eda.py", "--output-dir", "/artifacts"]

###############################################
# Stage final (default): usa a imagem da app
# Assim, `docker build -f EDAPipeline/Dockerfile -t edapipeline:latest EDAPipeline`
# produzirá a imagem de aplicação por padrão.
FROM app AS release
CMD ["python", "eda.py", "--output-dir", "/artifacts"]