# Edição de reels — @transformandocomashopee

Esteira de edição no GitHub Actions para economizar tokens.
A geração do clipe UGC (mãos + produto, sem rosto) acontece no Muse;
toda a edição roda aqui: juntar clipes, moldura rosa/lilás, gancho,
preço datado, CTA com palavra-chave, piano de fundo + ruídos naturais
sutis, espera do produto na base (`--hold-at`/`--hold-seconds`,
velocidade normal, sem câmera lenta).

## Como usar
1. Subir o clipe bruto como asset do release `fila-edicao`.
2. Actions → "Editar reel achadinhos" → Run workflow com gancho,
   preço + data, palavra-chave e hold.
3. Baixar `reel-pronto.mp4` do release/artefato (artefato expira em
   1 dia; bruto é apagado ao fim da edição — nada fica guardado
   além de 24h).

Música: piano CC BY (crédito na legenda). Legenda leva #publi,
marcação de conteúdo de IA e crédito da música.
