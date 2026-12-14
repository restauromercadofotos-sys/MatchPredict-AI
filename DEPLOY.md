# Publicar no GitHub Pages

1. Use um repositório dedicado com a branch padrão `main`. Para hospedagem no plano gratuito pessoal, use um projeto público apenas se o código e todos os dados versionados puderem ser redistribuídos. O site pode ser público mesmo com repositório privado.
2. Envie o projeto, incluindo `.github/workflows/matchpredict.yml`, os arquivos de dados e o lockfile. Habilite Actions e permita as ações oficiais do GitHub. A política do repositório precisa permitir ao job `refresh` gravar em `main`. Se a proteção exigir PR, adapte o fluxo de persistência com revisão antes de publicar. Não conceda acesso de escrita a PRs externos.
3. Em **Settings → Pages → Build and deployment → Source**, escolha **GitHub Actions**. Restrinja o ambiente `github-pages` à branch `main`. Aprovação manual nesse ambiente interrompe a publicação autônoma.
4. Opcionalmente, configure `CONTEXT_URLS` em **Settings → Secrets and variables → Actions → New repository secret** conforme [SOURCES.md](SOURCES.md). Use apenas fontes autorizadas. As informações processadas podem aparecer no histórico público. Não inclua credenciais em URLs.
5. Em **Actions → MatchPredict AI → Run workflow**, selecione `main`. Verifique os jobs `verify`, `refresh` e `deploy`. Abra a URL do ambiente e confira a data e a disponibilidade dos placares. Uma execução concluída pode preservar dados anteriores quando a fonte estiver desatualizada.

O fluxo executa testes e build em PRs. Em pushes para main, execuções manuais em main e a cada hora no minuto 23 UTC, também atualiza o histórico, refaz a avaliação e publica somente `dist/`. As credenciais de contexto são fornecidas exclusivamente ao passo de coleta. A gravação usa o token efêmero do Actions. O fluxo evita sobrescrever histórico concorrente e interrompe a publicação se o push falhar. Nesse caso, execute novamente a partir da versão mais recente de main.

O agendamento pode sofrer atraso. Em projetos públicos sem atividade por 60 dias, confira se é preciso reativá-lo. Monitore consumo de minutos e armazenamento no plano contratado. Se o workflow falhar antes da implantação, a versão anterior continuará no ar e o aviso de idade dependerá do relógio do navegador.

Referências do GitHub — [configuração do Pages](https://docs.github.com/pt/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) e [limites do agendamento](https://docs.github.com/pt/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule).

O motor 2.0 roda na atualização do Python, com paralelismo numérico limitado no executor. A branch principal recebe os JSONL de data/journal antes do deploy. O intervalo real pode variar por atraso ou omissão de eventos do Actions. Para cotações, consulte [ODDS.md](ODDS.md). Para escalações, consulte [EXTRAS.md](EXTRAS.md). Ambos são opcionais e possuem permissões separadas. Mantenha as chaves em Secrets. O build do Vite não lê os segredos.
