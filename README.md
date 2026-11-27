# kingquest-postagens

Fila de publicações automáticas do Instagram @kingquestofc.

- **9h** (Brasília): Reels — `fila/AAAA-MM-DD/video.mp4` + `legenda-video.txt`
- **14h** (Brasília): carrossel — `fila/AAAA-MM-DD/carrossel-1.jpg … carrossel-N.jpg` + `legenda-carrossel.txt`

As mídias são servidas pelo GitHub Pages (a API do Instagram exige URL pública).
Depois de publicar, o workflow grava `publicado-video.json` / `publicado-carrossel.json` na pasta do dia para não repetir.

Secrets: `IG_TOKEN` e `IG_USER_ID`. O workflow "Conferir token" avisa (por e-mail do GitHub) quando o token estiver perto de vencer.

Teste manual: Actions › Publicar no Instagram › Run workflow (com "Modo teste" marcado).
