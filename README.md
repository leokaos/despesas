# BUILD

`mvnw versions:set -DnewVersion={newVersion}`

Faz o bump da versão

`mvnw clean install -P prod`

Faz o build da aplicação EAR, Angular e do pacote Python do crawler. Requer Python com pip instalado e disponível no `PATH`. O build instala as dependências em um ambiente virtual isolado e gera o wheel do crawler.

Para executar somente o build do crawler:

`mvnw -pl despesas-crawler compile`

O ambiente virtual e o wheel gerado ficam em `despesas-crawler/target`. Para iniciar a API localmente após o build, no diretório `despesas-crawler`:

Windows:

`target\venv\Scripts\python -m uvicorn despesas_crawler.main:app --reload`

Linux/macOS:

`target/venv/bin/python -m uvicorn despesas_crawler.main:app --reload`

`git add . && git push`

Finaliza a versão com os pacotes e versão atual

`mvnw clean deploy`

No módulo despesas-image, gera a imagem docker e faz o push para hub

`mvnw flyway:migrate -Dflyway.url=jdbc:postgresql://localhost:5432/despesas -Dflyway.user=despesas -Dflyway.password=******* -Dflyway.locations=filesystem:sql/ -Dflyway.schemas=despesas_db`