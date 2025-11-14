FROM python:3.11-slim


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
CMD ["python", "EDAPipeline/eda.py", "--output-dir", "/artifacts"]
#Definindo imafem do jenkins 
FROM jenkins/jenkins 

#Definindo usuario root
USER root

#Executando atualizacao do sistema
RUN apt-get update && apt-get upgrade -y

#limpando arquivos desnecessarios
RUN apt-get clean

#Voltando a usuario jenkins
USER jenkins 