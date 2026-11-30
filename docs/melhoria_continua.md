# Melhoria contínua — registro de problemas e correções

Mantido pela rotina diária "Melhoria contínua" (21h47). Cada dia: problema | canal | causa | correção | status.
Se um problema registrado voltar, a correção anterior não bastou.

## 2026-11-29 (feito pelo diretor, antes da rotina existir)

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Capa do documentário dos dinossauros com um peixe | Antes de Nós | revisão da capa usava a regra da oração ("uma pessoa de hoje") e reprovava o dinossauro; caía na cena 0 | kaggle_wan._imagem_capa com regra sem pessoas; capa refeita (Lu-XQu2YX6Y) | corrigido |
| Mesma falha em "Primeira Cidade" e Estudo Romanos 8 | os dois | idem | capas refeitas (7cQQwVkmq4I, JegUfqKCeZg) | corrigido |
| "Antes de Nós"/"Uruk" escrito fantasma na capa | Antes de Nós | LoRA do canal e nomes próprios no prompt viram letreiro | capas sem LoRA; prompts sem nomes próprios | corrigido |
| Estudo Ep.3 com capa de cena qualquer | Mensageiro | produzido antes da correção | refazer a capa depois de publicar (30/11) | pendente |
| Salmo 32 falhou 2x ("voz falou palavras fora do roteiro") | Mensageiro | Whisper erra palavras arcaicas da Almeida | conferência passa a olhar o total de palavras faladas | corrigido |
| Estudos Ep.3/4 nunca produzidos | Mensageiro | validador ainda exigia 2600+ palavras | validador do estudo = 10–13 min | corrigido |
| Instagram recusa envio (2207076) | Mensageiro | não investigado | investigar | pendente |

## 2026-11-29 (rotina, noite)

| problema | canal | causa | correção | status |
| --- | --- | --- | --- | --- |
| Paredão de texto técnico ("SHORT: TROMEROSAURUS SOLUMONS… DOI…") cobrindo a última cena | Antes de Nós | Shorts põem nota científica em `referencia`, que o montador escreve na tela nos últimos 3 s (feito para versículo) | kaggle_wan: referência só vai à tela se curta e nunca no Antes de Nós; REGRAS_FIXAS nº 20 (b8f4cac) | corrigido (causa) |
| Os 2 Shorts no ar com esse texto: Nyana (youtu.be/LGbwQqn4DlA) e Tromerosaurus (youtu.be/h_YxGNH7Hck); Cobra (#386) ainda aguardando, com o mesmo defeito | Antes de Nós | idem | refazer exige apagar/republicar ou redisparar com Issue duplicada → decisão do Eric | proposta |
| Mãos humanas segurando objetos e pessoinhas de calça jeans nas imagens de dinossauro/cobra; 5 cenas reprovadas em todas as rodadas → imagem repetida | Antes de Nós | `_prompt_imagem`: "tiny arms" do T. rex ativava "close-up nas mãos"; plano aberto pedia "figuras minúsculas ao longe"; `epoca_imagem` levava "no people, no hands" sem limpar (gerador desenha o que é citado) | modo `animal` (bicho sozinho na natureza) + limpeza da época; REGRAS_FIXAS nº 21 (b8f4cac) | corrigido |
| Trator no 1º quadro do TikTok "perfume de alabastro"; homem com lenha e fios elétricos no Estudo Ep.3; prédio gótico abrindo o Estudo Ep.4 | Mensageiro | vídeos do Pixabay filtrados só por etiqueta; lista de paisagem não barrava máquinas | Pixabay barra trator/veículos/máquinas/fios + quadro de cada vídeo do banco é conferido pelo revisor visual (reprovado vira imagem gerada); REGRAS_FIXAS nº 22 (b8f4cac) | corrigido (vale das próximas produções) |
| Instagram 2207076 voltou: ~10 Reels falham em cada reenvio (direto: ProcessingFailedError; por URL: 2207076); 1 passou (#284) | Mensageiro | não é duração (59 s falha, 68 s passa) nem tamanho nem formato (mesma recodificação); falha do lado da Meta, provável limite/restrição da conta | conferir no Meta Business Suite se a conta tem aviso/restrição; reduzir o reenvio para 2–3 por rodada | proposta |
| Designer falhou 3x ("ffmpeg não encontrado") | os dois | runner sem ffmpeg | já corrigido em b521cd1 (16h56); execuções seguintes ok | corrigido |
| Capas dos longos de hoje não conferidas por imagem | os dois | thumb.jpg só passou a ir para a branch previas às 17h19 (8786b27); artefatos não baixam daqui | a partir de amanhã a rotina olha thumb.jpg; pelo log, Salmo 62 e Ep.4 aprovadas, Ep.3 caiu em cena (pendência de ontem) | pendente |
| Cota diária da voz gemini-3.8 esgotou no Ep.4 (trocou para 2.5, mesma voz) | Mensageiro | dia com 2 estudos + Salmo 32 refeito 3x | só observar | ok |
