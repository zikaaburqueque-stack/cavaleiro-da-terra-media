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

## 16/12/2026 — Slime e Espadão com 10 níveis

Teste automático (`godot --headless --path . -- --autotest`): **171 verificações ok, 0 falhas**.

Novas verificações: folha do Slime carregada com todos os golpes; sem animação nem ataque aéreo
(atacar no ar não faz nada); 10 níveis com 10 ataques diferentes; Nv1 Corte Leve acerta; Golpe Pesado
bloqueado no Nv1 e liberado no Nv2 (toque); sem Combo Triplo antes do Nv3 e atk1 → atk2 → atk3 no Nv3;
Contra-Golpe logo depois da esquiva (Nv4); carregar e soltar o Ataque Carregado (Nv5); Corte Ascendente
bloqueado no Nv7 e liberado no Nv8; Impacto no Chão e Lâmina Colossal bloqueados no Nv5; as 4 habilidades
causam dano no Nv10; golpe final depois do Combo Triplo.

Também conferido com capturas de tela do jogo rodando (Godot com tela virtual): parado, Corte Leve,
Golpe Pesado, Corte Ascendente, Investida Gelatinosa, Redemoinho e Lâmina Colossal.

Limitações conhecidas: os inimigos, chefes e cenários ainda são os de antes — trocá-los pelos da arte de
referência (Soldados Corrompidos, Bestas das Sombras, Criaturas do Pântano, Construtos Antigos, Senhor da
Fortaleza, Bruxa do Lamento, Colosso Esquecido, Serpente e os 6 cenários novos) fica para as próximas etapas.

### Ataque automático e controles do celular (16/12/2026)

Pedido do Léo: sem botões de bater; o Slime ataca sozinho (celular e computador). No celular ficam
joystick, pular, esquivar, interagir e poção. Teste automático: **163 verificações ok, 0 falhas** —
inclui: sem teclas de ataque; não ataca sem inimigo perto; vira para o inimigo atrás; no ar não ataca;
cada nível acrescenta seu golpe à rodada automática (Golpe Pesado, Combo Triplo, Contra-Golpe depois da
esquiva, Carregado, Corte Ascendente) e os especiais saem sozinhos (Investida em inimigo longe, Redemoinho/
Impacto no Chão com vários em volta, Lâmina Colossal com a tela cheia). Conferido também em capturas de
tela com os controles de toque ligados.
