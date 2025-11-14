# EDAPipeline — EDA (Docker + Jenkins)

Este arquivo mostra como usar o `Dockerfile` e o `Jenkinsfile` atualizados para construir e executar a imagem da aplicação.

Resumo rápido
- Use `EDAPipeline/Dockerfile` para criar a imagem da aplicação.
- No pipeline, builde a imagem e execute um container que monta `./artifacts` para capturar os artefatos.

Comandos locais

```bash
docker build -t edapipeline:latest -f EDAPipeline/Dockerfile .
mkdir -p artifacts
docker run --rm -v "$(pwd)/artifacts:/artifacts" edapipeline:latest
```

Integração com Jenkins

O `EDAPipeline/Jenkinsfile` foi atualizado para executar `docker build` e `docker run`. Se o executor do Jenkins não tiver Docker instalado, use um agente que tenha ou configure o Plugin Docker do Jenkins.

Notas de segurança e boas práticas
- Não inclua credenciais em texto plano no Dockerfile ou no repositório. Use as credenciais do Jenkins para push em registries.
- Para imagens menores, prefira `python:3.X-slim` e remova pacotes temporários (como feito no Dockerfile).
