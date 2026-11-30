# Aura Clicker

Clique no 6-7 para ganhar aura. Compre brainrots para produzir aura por segundo, invista em melhorias e faça cinco ascensões até o GOAT. Depois do GOAT, os brainrots avançados e as conquistas continuam disponíveis como objetivos da coleção.

## Economia

- A rodada começa com 1 aura por clique antes dos multiplicadores. O clique ou espaço anima o 6-7 sem reiniciar a fase da oscilação.
- Cada brainrot comprado entra em produção. O preço da unidade seguinte é o custo base multiplicado pelo fator de crescimento elevado ao número de unidades ativas, arredondado para cima.
- Mewing melhora o rendimento de um tipo de brainrot em 15% por nível, até 75% no nível 5. O primeiro nível custa oito vezes o preço base desse brainrot e os seguintes custam 2,2 vezes o anterior antes do arredondamento.
- O bônus de produção dos phonks comprados é somado. A faixa selecionada toca em loop. O botão triangular oferece oito segundos de prévia e em seguida retorna à faixa selecionada. A música do Ohio tem prioridade.
- Todas as poses adquiridas somam sua porcentagem de APS às recompensas de cada clique. Equipar uma delas escolhe a ilustração exibida no jogo.

`APS = soma das produções por brainrot com Mewing × (1 + bônus Phonk / 100) × prestígio`

`Aura/clique = prestígio + APS × bônus das poses / 100`

Durante o Ohio, o resultado do clique é multiplicado por 2. Frações de aura se acumulam entre ganhos até formar unidades inteiras.

### NPC e ganhos offline

O NPC calcula o ganho usando a APS registrada no salvamento e o tempo longe do jogo, limitado a **30 dias**. O valor creditado é arredondado para baixo. O Mewing integra a APS salva e o NPC aplica sua própria taxa offline sobre essa APS.

| Nível NPC | Custo em aura | Fração da APS creditada por segundo offline |
| --- | ---: | ---: |
| 1 | 5.000 | 0,002% |
| 2 | 40.000 | 0,004% |
| 3 | 250.000 | 0,007% |
| 4 | 1.800.000 | 0,012% |

No nível final, 30 dias fora equivalem a 311,04 segundos de produção à APS salva. O resumo de volta mostra a duração contabilizada e a aura creditada. O horário do save é atualizado ao coletar o resumo.

### In Ohio

O jogo sorteia um cooldown uniforme entre 180 e 300 segundos de jogo ativo. Quando termina, Abacatudo aparece por até 25 segundos. Clicar nele inicia 120 segundos de aura dobrada por clique e a trilha do evento. A barra mostra o tempo e sinaliza os últimos 15 segundos. Encerrar o buff ou deixar a aparição expirar inicia outro cooldown sorteado. Ao reabrir um save, o evento retoma o tempo restante da aparição, do buff ou do cooldown.

## Prestígio

| Tier | Nome | Aura vitalícia mínima | Bônus permanente |
| --- | --- | ---: | ---: |
| 0 | Iniciante | 0 | 1× |
| 1 | Sigma | 1.000.000 | 2× |
| 2 | Rizzler | 10.000.000 | 5× |
| 3 | Ohio Emperor | 100.000.000 | 12× |
| 4 | Gigachad | 1.000.000.000 | 25× |
| 5 | G.O.A.T. | 10.000.000.000 | 67× |

Cada ascensão avança um tier, zera a aura disponível, as frações da rodada e os geradores ativos. As estatísticas vitalícias, conquistas, níveis Mewing, NPC, faixas e poses adquiridas permanecem no slot. O GOAT exige ter chegado ao tier 4 e cumprido o total de 10 bilhões de aura vitalícia. A ascensão salva imediatamente e o tier 5 ativa o efeito rainbow no 6-7 e no indicador de prestígio.

Após cada reset, o Caprino Prismatico de 15 aura pode ser recomprado com 8, 3, 2, 1 e 1 cliques, respectivamente. A loja e a coleção seguem a ordem crescente de fama. Cada posição mantém o custo, o fator de crescimento e a produção base da sua faixa. O Tung Tung Tung Sahur ocupa a última faixa. Os saves mantêm o inventário e o Mewing associados aos mesmos personagens. Ao carregar a partida, o jogo recalcula a produção conforme os novos rendimentos. Do tier 5 em diante, o custo crescente das cópias e a coleção completa sustentam o jogo após o objetivo principal.

## Conquistas e platina

O painel **Progresso** mostra aura vitalícia, cliques, tempo de jogo e o progresso das medalhas. Os nomes e critérios dos dois selos secretos são revelados ao desbloqueá-los. A tabela contém spoilers.

| Conquista | Critério | Selo |
| --- | --- | --- |
| Primeiro Clique | 1 clique manual | Bronze |
| Aquecendo os Dedos | 100 cliques manuais | Bronze |
| Sigma na Prática | 1.000 cliques manuais | Prata |
| Grindset Pesado | 10.000 cliques manuais | Prata |
| 100k Clicks | 100.000 cliques manuais | Ouro |
| Capitalista Brainrot | Comprar o primeiro gerador | Bronze |
| Milionário de Aura | Ganhar 1 milhão de aura vitalícia | Prata |
| Bilionário de Aura | Ganhar 1 bilhão de aura vitalícia | Ouro |
| Primeiro Reset | Ascender a Sigma | Prata |
| Membro do Ohio | Ativar o buff do Abacatudo | Prata secreta |
| O G.O.A.T. | Chegar ao tier 5 | Ouro |
| 1 Hora de Puro Foco | Jogar por 3.600 segundos | Prata |
| Esquadrão 6-7 | Ter 67 brainrots ativos no mesmo run | Ouro secreta |
| Coleção Completa | Ter ao menos 1 unidade de cada tipo no mesmo run | Ouro |
| Aura de Platina | Desbloquear as outras 14 conquistas, incluindo as secretas | Platina |

## Verificação de entrega

- [x] Catálogo com 20 brainrots, 10 poses e seus PNGs transparentes individuais.
- [x] Renderização das seis abas, coleção rolável, splash, resumo offline, medalhas, transição e GOAT.
- [x] Reprodução via SDL das 20 faixas e da trilha Ohio. A saída usada no teste foi simulada.
- [x] Inicialização, volume e encerramento do Ohio com o dispositivo de áudio indisponível.
- [x] Fórmula combinada da economia nos seis tiers, desbloqueio sequencial, retorno pós-reset e limite offline.
- [x] Save/load em banco temporário com catálogo antigo, faixas e poses equipadas, evento Ohio, estatísticas, conquistas e saldo acima do limite de 64 bits do SQLite.
- [x] 300 quadros com dois milhões de brainrots e um clique por quadro, medidos sem janela e sem espera pelo limitador de FPS. O p95 foi 4,87 ms com Ohio inativo e 5,18 ms com Ohio ativo.
- [x] Testes automatizados com `python -m pytest -q`, lint com `python -m ruff check` e revisão com `git diff --check`.

## Catálogos de balanceamento

### Brainrots

| Brainrot | Custo inicial | Fator de preço | Aura/s por unidade |
| --- | ---: | ---: | ---: |
| Caprino Prismatico | 15 | 1,13 | 0,1 |
| Granchietto Cassetto | 60 | 1,13 | 0,5 |
| Gufetto Gelatino | 300 | 1,14 | 2,5 |
| Alpacina Fiorentina | 1.400 | 1,14 | 12 |
| Balenina Tubettina | 7.000 | 1,15 | 60 |
| Furettino Saturnino | 32.000 | 1,15 | 300 |
| Medusella Ombrella | 150.000 | 1,16 | 1.500 |
| Iguanino Pizzarino | 700.000 | 1,16 | 7.500 |
| Polpino Mokaccino | 3.200.000 | 1,17 | 37.000 |
| Fragolina Rotellina | 15.000.000 | 1,17 | 180.000 |
| Bobrito Bandito | 60.000.000 | 1,18 | 720.000 |
| Bombombini Gusini | 240.000.000 | 1,18 | 2.800.000 |
| Lirilì Larilà | 960.000.000 | 1,19 | 11.000.000 |
| Chimpanzini Bananini | 3.800.000.000 | 1,19 | 42.000.000 |
| Cappuccino Assassino | 15.000.000.000 | 1,20 | 160.000.000 |
| Brr Brr Patapim | 60.000.000.000 | 1,20 | 610.000.000 |
| Bombardino Crocodilo | 240.000.000.000 | 1,21 | 2.300.000.000 |
| Ballerina Cappuccina | 960.000.000.000 | 1,21 | 8.700.000.000 |
| Tralalero Tralala | 3.800.000.000.000 | 1,22 | 33.000.000.000 |
| Tung Tung Tung Sahur | 15.000.000.000.000 | 1,22 | 125.000.000.000 |

### Poses de ego

| Pose | Custo | APS adicionada por clique |
| --- | ---: | ---: |
| Mirror Pin | 300 | 1% |
| Hood Stare | 1.800 | 1,5% |
| Jaw Flex | 9.000 | 2% |
| Main Character Walk | 45.000 | 3% |
| Shoulder Pop Freeze | 220.000 | 4% |
| Aura Lock-In | 1.100.000 | 6% |
| Rizz Heart | 5.500.000 | 7% |
| Over the Shoulder | 27.000.000 | 8% |
| Thunder Stance | 130.000.000 | 9% |
| Rainbow Coronation | 650.000.000 | 10% |

### Phonks

| Faixa | Custo | Bônus de produção |
| --- | ---: | ---: |
| ACELERADA | 400 | 4% |
| AURA | 900 | 6% |
| Dia De Fiesta | 1.800 | 8% |
| FENOMENAL | 3.500 | 10% |
| GLORY | 6.500 | 12% |
| HOMAGE FUNK | 12.000 | 14% |
| LOS VOLTAJE | 22.000 | 16% |
| LUA NA PRAÇA | 40.000 | 18% |
| MONTAGEM BAILÃO | 75.000 | 20% |
| MONTAGEM DIREÇÃO | 140.000 | 22% |
| MONTAGEM RUGADA | 260.000 | 24% |
| MONTAGEM XONADA | 480.000 | 26% |
| NO BATIDÃO | 900.000 | 28% |
| SEM SAÍDA | 1.650.000 | 30% |
| XONADA FUNK | 3.000.000 | 32% |
| LUNA BALA | 5.500.000 | 34% |
| MONTAGEM TOMADA | 10.000.000 | 36% |
| TIKI TIKI | 18.000.000 | 38% |
| Yara Yara Ya Phonk | 33.000.000 | 40% |
| NUNCA MUDA | 60.000.000 | 45% |
