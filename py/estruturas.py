"""Estruturas de dados usadas pela rede social, sem coleções prontas de busca."""


class TabelaHash:
    """Tabela de dispersão com encadeamento para buscar usuários por @usuario."""

    def __init__(self, tamanho=4093):
        self.tamanho = tamanho
        self.baldes = [[] for _ in range(tamanho)]

    def _indice(self, chave):
        """Hash polinomial: mistura cada caractere e reduz ao tamanho da tabela."""
        valor = 0
        for caractere in chave:
            valor = (valor * 31 + ord(caractere)) % self.tamanho
        return valor

    def inserir(self, chave, valor):
        """Insere ou atualiza uma chave; colisões ficam na lista do mesmo balde."""
        balde = self.baldes[self._indice(chave)]
        for par in balde:
            if par[0] == chave:
                par[1] = valor
                return
        balde.append([chave, valor])

    def buscar(self, chave):
        """Devolve o valor da chave ou None; custo médio O(1)."""
        for par in self.baldes[self._indice(chave)]:
            if par[0] == chave:
                return par[1]
        return None


class HeapMax:
    """Heap binária de máximo; a função melhor(a, b) define a prioridade."""

    def __init__(self, melhor):
        self.dados = []
        self.melhor = melhor

    def inserir(self, valor):
        """Insere no fim e sobe até restaurar a propriedade da heap: O(log n)."""
        self.dados.append(valor)
        i = len(self.dados) - 1
        # A troca com o pai continua até a prioridade ficar na posição certa.
        while i > 0:
            pai = (i - 1) // 2
            if not self.melhor(self.dados[i], self.dados[pai]):
                break
            self.dados[i], self.dados[pai] = self.dados[pai], self.dados[i]
            i = pai

    def retirar(self):
        """Remove o melhor elemento e desce a raiz: O(log n)."""
        if not self.dados:
            return None
        melhor = self.dados[0]
        ultimo = self.dados.pop()
        if self.dados:
            self.dados[0] = ultimo
            i = 0
            # Escolhe sempre o filho de maior prioridade para descer a raiz.
            while True:
                filho = 2 * i + 1
                if filho >= len(self.dados):
                    break
                direito = filho + 1
                if direito < len(self.dados) and self.melhor(self.dados[direito], self.dados[filho]):
                    filho = direito
                if not self.melhor(self.dados[filho], self.dados[i]):
                    break
                self.dados[i], self.dados[filho] = self.dados[filho], self.dados[i]
                i = filho
        return melhor


class Grafo:
    """Listas de adjacência para seguir (dirigido) e comunidade (não dirigido)."""

    def __init__(self, maior_id):
        self.saidas = [[] for _ in range(maior_id + 1)]
        self.entradas = [[] for _ in range(maior_id + 1)]
        self.vizinhos = [[] for _ in range(maior_id + 1)]

    def adicionar(self, seguidor, seguido):
        """Registra uma conexão dirigida e sua versão não dirigida em O(1)."""
        self.saidas[seguidor].append(seguido)
        self.entradas[seguido].append(seguidor)
        self.vizinhos[seguidor].append(seguido)
        if seguidor != seguido:
            self.vizinhos[seguido].append(seguidor)

    def comunidades(self, ids):
        """BFS em O(V+E), devolvendo tamanhos e quantidade de isolados."""
        visitado = [False] * len(self.vizinhos)
        tamanhos = []
        isolados = 0
        for inicio in ids:
            if visitado[inicio]:
                continue
            if not self.vizinhos[inicio]:
                isolados += 1
            fila = [inicio]
            visitado[inicio] = True
            posicao = 0
            while posicao < len(fila):
                atual = fila[posicao]
                posicao += 1
                for proximo in self.vizinhos[atual]:
                    if not visitado[proximo]:
                        visitado[proximo] = True
                        fila.append(proximo)
            tamanhos.append(len(fila))
        return tamanhos, isolados


class NoAVL:
    """Nó da AVL com uma data e todos os posts publicados nesse dia."""

    def __init__(self, data, post):
        self.data = data
        self.posts = [post]
        self.esquerda = None
        self.direita = None
        self.altura = 1


class ArvoreAVL:
    """Índice balanceado por data; mantém posts da mesma data no mesmo nó."""

    def __init__(self):
        self.raiz = None

    def _altura(self, no):
        return no.altura if no else 0

    def _atualizar(self, no):
        no.altura = 1 + max(self._altura(no.esquerda), self._altura(no.direita))

    def _direita(self, no):
        """Corrige um ramo pesado à esquerda por rotação à direita."""
        nova_raiz = no.esquerda
        no.esquerda = nova_raiz.direita
        nova_raiz.direita = no
        self._atualizar(no)
        self._atualizar(nova_raiz)
        return nova_raiz

    def _esquerda(self, no):
        """Corrige um ramo pesado à direita por rotação à esquerda."""
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda
        nova_raiz.esquerda = no
        self._atualizar(no)
        self._atualizar(nova_raiz)
        return nova_raiz

    def inserir(self, data, post):
        """Insere post por data e rebalanceia o caminho: O(log d)."""
        self.raiz = self._inserir(self.raiz, data, post)

    def _inserir(self, no, data, post):
        if no is None:
            return NoAVL(data, post)
        if data < no.data:
            no.esquerda = self._inserir(no.esquerda, data, post)
        elif data > no.data:
            no.direita = self._inserir(no.direita, data, post)
        else:
            no.posts.append(post)
            return no

        self._atualizar(no)
        saldo = self._altura(no.esquerda) - self._altura(no.direita)
        if saldo > 1:
            if data > no.esquerda.data:
                no.esquerda = self._esquerda(no.esquerda)  # esquerda-direita
            return self._direita(no)
        if saldo < -1:
            if data < no.direita.data:
                no.direita = self._direita(no.direita)  # direita-esquerda
            return self._esquerda(no)
        return no

    def entre(self, inicio, fim):
        """Busca intervalo inclusivo sem entrar em ramos fora dele: O(log d + r)."""
        resultado = []
        self._entre(self.raiz, inicio, fim, resultado)
        return resultado

    def _entre(self, no, inicio, fim, resultado):
        if no is None:
            return
        if inicio < no.data:
            self._entre(no.esquerda, inicio, fim, resultado)
        if inicio <= no.data <= fim:
            for post in no.posts:
                resultado.append(post)
        if no.data < fim:
            self._entre(no.direita, inicio, fim, resultado)


class MergeSort:
    """Ordenação estável O(n log n) com comparador melhor(a, b)."""

    @staticmethod
    def ordenar(itens, melhor):
        """Devolve lista nova, dividindo e intercalando com comparador próprio."""
        if len(itens) <= 1:
            return itens[:]
        meio = len(itens) // 2
        esquerda = MergeSort.ordenar(itens[:meio], melhor)
        direita = MergeSort.ordenar(itens[meio:], melhor)
        saida = []
        i = j = 0
        while i < len(esquerda) and j < len(direita):
            if melhor(esquerda[i], direita[j]):
                saida.append(esquerda[i])
                i += 1
            else:
                saida.append(direita[j])
                j += 1
        while i < len(esquerda):
            saida.append(esquerda[i])
            i += 1
        while j < len(direita):
            saida.append(direita[j])
            j += 1
        return saida
