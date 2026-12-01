# ZERO KEY MANAGER

Painel simples para gerar e revogar chaves de acesso. Não injeta código nem interage com jogos ou aplicativos de terceiros.

## Publicar no Render
1. Envie todo o conteúdo deste projeto para um repositório GitHub.
2. No Render, escolha **New > Blueprint** e selecione o repositório.
3. Defina `ADMIN_PASSWORD` como uma senha forte quando solicitado.
4. O `SECRET_KEY` é gerado pelo Render.
5. Faça o deploy.

## Importante sobre armazenamento
Esta versão usa SQLite local. No Render Free, os arquivos locais podem ser apagados em reinicializações/redeploys. Para guardar chaves permanentemente, configure um disco persistente (plano pago) ou migre o banco para PostgreSQL antes de usar em produção.

## Execução local
`pip install -r requirements.txt`
`ADMIN_PASSWORD='sua-senha' SECRET_KEY='uma-chave-longa' uvicorn app.main:app --reload`
