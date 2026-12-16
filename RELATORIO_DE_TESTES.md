# Relatório de testes — Etapa 1

## Como é testado
A cada envio, o GitHub Actions roda `godot --headless --path . -- --autotest`. O script `scripts/core/autotest.gd` **joga a fase de verdade**, apertando as ações de entrada (mover, pular, atacar, habilidades, interagir...) e conferindo o resultado em quadros de física.
A publicação só acontece se **todas** as verificações passarem e não houver nenhum erro de script no registro.

**Último resultado: 63 verificações ok, 0 falhas** (Godot 4.3, Linux, modo headless).

Também foi conferido no navegador (GitHub Pages): tela inicial, escolha de estilo, início da Vila, HUD e controles pelo teclado.

## O que o teste automático verifica
- Fase e cavaleiro são criados; mapa da Vila carregado (278 × 30 blocos); cavaleiro em pé no chão.
- Andar, pular (altura mínima), aterrissar e esquivar.
- Só existe o Espadão e não há troca de armas.
- Ataque básico e golpe carregado causam dano.
- No nível 1, as habilidades 2 e 4 ficam bloqueadas; o nível 4 aumenta o dano.
- As **4 habilidades** do Espadão entram em recarga e causam dano; o cavaleiro volta ao normal depois da Fúria do Sol Partido.
- Moedas ilimitadas (gastar não diminui); a forja melhora de graça e sobe o nível.
- Dano recebido e poção que cura.
- Estandarte: detectado, ativado, progresso salvo em arquivo, menu de descanso, forja e diário abrem, progresso recarregado.
- Morte, tela de derrota, retorno ao último estandarte com vida cheia.
- Portão trancado aberto com a chave.
- Chefe: arena fecha, Sentinela aparece, sai da introdução, entra na fase 2, é derrotada, vitória registrada, portões reabrem.
- Arco de saída conclui a região.
- Menus de pausa, configurações e controles; volta ao menu inicial.
- Arquivo de salvamento corrompido é ignorado sem travar.

## Limitações conhecidas
- O teste automático confere a lógica, mas não avalia a **sensação** do combate (ritmo, dificuldade, legibilidade). Isso depende de você jogar e dar retorno.
- No navegador, o primeiro carregamento demora alguns segundos (download do motor e dos recursos).
- No navegador, a opção "Tamanho da janela" não aparece (o navegador controla o tamanho); a tela cheia funciona.
- A arte é pixel art gerada por código (procedimentos de desenho escritos à mão para cada pose). É original e consistente, mas não tem o nível de detalhe de um artista dedicado.
- Música e efeitos são sintetizados; são originais, mas simples.

## Pendente para as próximas etapas (escopo do documento mestre)
| Etapa | Conteúdo |
|---|---|
| Feito | Regiões 2 a 6, novos inimigos, 3 chefes do documento e final da história |
| Pendente | Relíquias com efeitos especiais (o documento pede); ajustes de dificuldade a partir dos seus testes |
| Contínuo | Variações visuais de armadura por equipamento, ajustes de balanceamento a partir dos seus testes |

## Regiões 2 a 6 (teste automático)
- Todos os 7 tipos de inimigo lutam alguns segundos de verdade, recebem dano e podem ser derrotados.
- Cada região carrega, tem inimigos posicionados à mão e estandarte; o herói entra pela entrada.
- Floresta, Fortaleza e Santuário: o chefe aparece, chega à fase 2 e é derrotado; a vitória fica salva.
- Minas: o elevador se move. Todas as saídas levam à próxima região; o arco do Santuário mostra o final.
- Os mapas também passam por um verificador (`tools/check_maps.py`) que confere se dá para ir do início à saída alcançando estandartes, baús, chaves, pedras de memória e segredos.

## Mudanças de escopo registradas
- 15/12/2026 — a pedido do Léo: retiradas as armas Orbe, Adaga e Escudo; o Espadão passou a ter 4 níveis com 4 habilidades; moedas ilimitadas.

Nada do que está na tabela acima foi declarado como pronto.
