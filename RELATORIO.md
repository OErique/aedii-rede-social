# Relatório — Rede Social Simplificada

**Integrante:** Erick Rodrigues Dos Santos

## O que foi feito

Implementei as seis funcionalidades principais da atividade em Python: busca de usuário por tabela hash, sugestões por grafo e heap, comunidades por BFS, busca de posts por intervalo em árvore AVL, dois rankings top-k por heap e ranking de engajamento por Merge Sort. Também há um menu no terminal com validação de comandos. O bônus da API por argumentos (item 3.7) não foi implementado.

## Organização do código

- `py/aedlib.py`: leitura dos três CSVs, fornecida no projeto.
- `py/estruturas.py`: tabela hash, heap de máximo, grafo, árvore AVL e Merge Sort.
- `py/rede_social.py`: modelos de usuário e post, carga dos dados e regras de cada consulta.
- `py/main.py`: interface interativa, validação e apresentação dos resultados.
- `py/test_estruturas.py`: testes automatizados das estruturas e de consultas sobre os CSVs.

Para executar a partir da raiz: `python py/main.py`. Digite `AJUDA` para listar os comandos e `SAIR` para encerrar. Nenhum pacote externo é necessário.

## Escolhas das estruturas

**Hash.** Usei um hash polinomial: para cada caractere, multiplico o valor anterior por 31, somo o código do caractere e calculo o resto por 4093. A tabela tem 4093 baldes, número primo maior que os 2000 usuários da base. Colisões são tratadas por encadeamento em listas; na inserção, uma chave repetida atualiza o valor.

**Grafo.** Cada conexão `seguidor → seguido` entra nas listas de saídas e entradas. Uma terceira lista registra a ligação nos dois sentidos para as comunidades. Em `SUGERIR`, conto os caminhos de comprimento dois em um array indexado pelo ID, removo o próprio usuário e quem ele já segue, e uso uma heap de máximo para retirar os melhores. Em empates, o `@usuario` em ordem alfabética decide. A BFS das comunidades usa uma lista como fila e um índice de leitura, evitando remover o primeiro item repetidamente.

**AVL.** Cada nó guarda uma data e uma lista dos posts daquele dia. A inserção atualiza alturas e aplica as quatro situações de rotação (simples e duplas). Datas em `AAAA-MM-DD` podem ser comparadas como texto, pois a ordem alfabética coincide com a cronológica. A consulta só visita uma subárvore esquerda se ela puder conter data a partir do início, e só visita a direita se ela puder conter data até o fim. Uma lista ordenada precisaria deslocar elementos ao inserir novas datas.

**Heap.** Usei heap de máximo tanto para as sugestões como para `TOP_SEGUIDOS` e `TOP_CURTIDOS`: ela deixa o maior valor disponível na raiz. Assim, a extração produz a ordem pedida sem ordenar a lista inteira. Os empates em `TOP_SEGUIDOS` usam o `@usuario`; em `TOP_CURTIDOS`, o ID do post.

**Ordenação.** O ranking de engajamento usa Merge Sort próprio. A comparação é por `seguidores × 2 + soma das curtidas dos posts` em ordem decrescente e, em empate, por `@usuario` em ordem alfabética. O mesmo Merge Sort ordena os tamanhos das comunidades. Escolhi esse algoritmo porque mantém `O(n log n)` mesmo no pior caso.

## Complexidade de tempo

Considere `U` usuários, `E` conexões, `P` posts, `D` datas distintas, `C` candidatos a sugestões, `L₂` caminhos de comprimento dois examinados e `R` posts no intervalo. O carregamento inicial não está incluído no custo dos comandos.

| Comando | Custo | Motivo |
|---|---|---|
| `BUSCAR` | `O(1)` médio; `O(U)` pior caso | O balde do hash pode ter colisões. |
| `SUGERIR` | `O(U + L₂ + C log C + min(k,C) log C)` | Arrays de marcação, contagem dos caminhos, construção e retiradas da heap. |
| `COMUNIDADES` | `O(U + E + U log U)` | BFS visita vértices e arestas; Merge Sort ordena os tamanhos. |
| `POSTS_ENTRE` | `O(log D + R)` | AVL balanceada, poda dos ramos fora do intervalo e saída dos posts. |
| `TOP_SEGUIDOS` | `O(U log U + min(k,U) log U)` | Inserções e retiradas da heap. |
| `TOP_CURTIDOS` | `O(P log P + min(k,P) log P)` | Inserções e retiradas da heap. |
| `RANKING` | `O(U log U)` | Merge Sort de todos os usuários. |

## Testes executados

Executei `python -m unittest discover -s py -p 'test_*.py' -v`: cinco testes passaram. Eles verificam colisões do hash, ordem da heap e do Merge Sort, quatro casos de rotação da AVL, intervalo inclusivo, componentes e isolados, além de consultas com os dados reais. Também executei os comandos abaixo pelo menu:

| Entrada | Resultado observado |
|---|---|
| `BUSCAR @henrique_nascimento` | Henrique Nascimento; segue 10, tem 12 seguidores e 8 posts. |
| `BUSCAR @nao_existe` | `Usuário não encontrado.` |
| `SUGERIR @henrique_nascimento 3` | 3 sugestões; as três primeiras tiveram 2 conexões em comum. |
| `SUGERIR @mariana_gomes 999` | `Sugestões: 0` (usuária isolada). |
| `COMUNIDADES` | 76 comunidades, 58 isolados; maiores tamanhos: 930, 620, 310. |
| `POSTS_ENTRE 2025-09-01 2025-09-01` | 23 posts, incluindo os das duas pontas do intervalo. |
| `POSTS_ENTRE 2024-01-01 2024-12-31` | `Posts encontrados: 0`. |
| `POSTS_ENTRE 2025-09-02 2025-09-01` | Erro: data inicial posterior à final. |
| `TOP_SEGUIDOS 3` | 110, 109 e 109 seguidores nas três primeiras posições. |
| `TOP_CURTIDOS 3` | 2988, 1274 e 789 curtidas nas três primeiras posições. |
| `RANKING` | 2000 usuários; primeiro: `@zeca_pinto`, com 3012 pontos. |

Também testei `k` maior que o total: `TOP_SEGUIDOS 3000` devolveu 2000 usuários e `TOP_CURTIDOS 30000` devolveu 20000 posts nos testes automatizados. O programa valida `k` negativo, data inválida e intervalo invertido. Os arquivos CSV originais não foram modificados.
