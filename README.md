# kingquest-postagens

Fila de publicações automáticas do Instagram @kingquestofc. Horários de Brasília:

| Horário | Pasta em `fila/AAAA-MM-DD/` | Conteúdo |
|---|---|---|
| 09h | `09h-simulado-video/` | Questão de simulado em vídeo (`video.mp4` + `legenda.txt`) |
| 12h | `12h-simulado-carrossel/` | Questão de simulado em carrossel (`carrossel-1.jpg…` + `legenda.txt`) |
| 16h | `16h-questao-do-dia/` | Questão do dia em vídeo (`video.mp4` + `legenda.txt`) |
| 20h | `20h-questao-da-noite/` | Questão da noite em carrossel (`carrossel-1.jpg…` + `legenda.txt`) |

As mídias são servidas pelo GitHub Pages (a API do Instagram exige URL pública).
Depois de publicar, o workflow grava `publicado.json` na pasta do horário para não repetir.
O GitHub pode atrasar o agendamento em alguns minutos.

Secrets: `IG_TOKEN` e `IG_USER_ID`. O workflow "Conferir token" avisa (por e-mail do GitHub) quando o token estiver perto de vencer.

Teste manual: Actions › Publicar no Instagram › Run workflow (com "Modo teste" marcado; a pasta `fila/exemplo` serve para isso e nunca é publicada pelo agendamento).

## Stories
- Depois de cada **carrossel** (12h e 20h), as mesmas páginas são publicadas como stories (`story-N.jpg`, geradas por `stories.py`).
- Todo dia às **8h** o workflow "Verificar cargos novos" entra no kingquest.com.br (secrets `KQ_USUARIO` e `KQ_SENHA`), compara a lista de cargos com `cargos.json` e, se entrou cargo novo, publica um story "Simulados de <cargo> já disponíveis!" (`cargos.py`). Na primeira execução ele só salva a lista.
