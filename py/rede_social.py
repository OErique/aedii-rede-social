"""Carregamento dos registros e consultas da rede social."""

from estruturas import ArvoreAVL, Grafo, HeapMax, MergeSort, TabelaHash


class Usuario:
    """Dados de um usuário e contadores atualizados durante a carga."""

    def __init__(self, linha):
        self.id = int(linha[0])
        self.usuario = linha[1]
        self.nome = linha[2]
        self.data_cadastro = linha[3]
        self.posts = 0
        self.curtidas = 0

    def engajamento(self, seguidores):
        """Calcula seguidores × 2 + curtidas dos próprios posts."""
        return len(seguidores) * 2 + self.curtidas


class Post:
    """Uma postagem com autor, data, curtidas e texto."""

    def __init__(self, linha):
        self.id = int(linha[0])
        self.autor = int(linha[1])
        self.data = linha[2]
        self.curtidas = int(linha[3])
        self.texto = linha[4]


class RedeSocial:
    """Integra índice hash, grafo, AVL, heap e ordenação própria."""

    def __init__(self, linhas_usuarios, linhas_seguidores, linhas_posts):
        self.usuarios = []
        maior_id = 0
        for linha in linhas_usuarios:
            usuario = Usuario(linha)
            self.usuarios.append(usuario)
            if usuario.id > maior_id:
                maior_id = usuario.id

        # IDs são números do CSV; arrays dão acesso direto pelo índice.
        self.por_id = [None] * (maior_id + 1)
        self.por_usuario = TabelaHash()
        for usuario in self.usuarios:
            self.por_id[usuario.id] = usuario
            self.por_usuario.inserir(usuario.usuario, usuario)

        self.grafo = Grafo(maior_id)
        for linha in linhas_seguidores:
            seguidor, seguido = int(linha[0]), int(linha[1])
            self.grafo.adicionar(seguidor, seguido)

        self.posts = []
        self.datas = ArvoreAVL()
        for linha in linhas_posts:
            post = Post(linha)
            self.posts.append(post)
            self.datas.inserir(post.data, post)
            autor = self.por_id[post.autor]
            autor.posts += 1
            autor.curtidas += post.curtidas

    def buscar(self, apelido):
        """Consulta o hash e devolve o usuário ou None."""
        return self.por_usuario.buscar(apelido)

    def sugerir(self, usuario, k):
        """Conta caminhos de comprimento 2 e seleciona os melhores via heap."""
        id_usuario = usuario.id
        quantidade = [0] * len(self.por_id)
        segue = [False] * len(self.por_id)
        segue[id_usuario] = True
        for seguido in self.grafo.saidas[id_usuario]:
            segue[seguido] = True

        candidatos = []
        for seguido in self.grafo.saidas[id_usuario]:
            for candidato in self.grafo.saidas[seguido]:
                if not segue[candidato]:
                    # O primeiro caminho descoberto cria o candidato; os demais
                    # aumentam a contagem de conexões em comum.
                    if quantidade[candidato] == 0:
                        candidatos.append(candidato)
                    quantidade[candidato] += 1

        def melhor(a, b):
            if quantidade[a] != quantidade[b]:
                return quantidade[a] > quantidade[b]
            return self.por_id[a].usuario < self.por_id[b].usuario

        heap = HeapMax(melhor)
        for candidato in candidatos:
            heap.inserir(candidato)
        saida = []
        while len(saida) < k and heap.dados:
            candidato = heap.retirar()
            saida.append((self.por_id[candidato], quantidade[candidato]))
        return saida

    def comunidades(self):
        """Devolve tamanhos decrescentes e isolados; BFS fica na classe Grafo."""
        ids = [usuario.id for usuario in self.usuarios]
        tamanhos, isolados = self.grafo.comunidades(ids)
        return MergeSort.ordenar(tamanhos, lambda a, b: a >= b), isolados

    def posts_entre(self, inicio, fim):
        """Consulta a AVL por intervalo inclusivo de datas."""
        return self.datas.entre(inicio, fim)

    def top_seguidos(self, k):
        """Extrai os k usuários com mais seguidores de uma heap própria."""
        def melhor(a, b):
            seguidores_a = len(self.grafo.entradas[a.id])
            seguidores_b = len(self.grafo.entradas[b.id])
            if seguidores_a != seguidores_b:
                return seguidores_a > seguidores_b
            return a.usuario < b.usuario
        heap = HeapMax(melhor)
        for usuario in self.usuarios:
            heap.inserir(usuario)
        saida = []
        while len(saida) < k and heap.dados:
            saida.append(heap.retirar())
        return saida

    def top_curtidos(self, k):
        """Extrai os k posts com mais curtidas de uma heap própria."""
        def melhor(a, b):
            if a.curtidas != b.curtidas:
                return a.curtidas > b.curtidas
            return a.id < b.id
        heap = HeapMax(melhor)
        for post in self.posts:
            heap.inserir(post)
        saida = []
        while len(saida) < k and heap.dados:
            saida.append(heap.retirar())
        return saida

    def ranking(self):
        """Ordena todos por engajamento decrescente e @usuario crescente."""
        def melhor(a, b):
            pontos_a = a.engajamento(self.grafo.entradas[a.id])
            pontos_b = b.engajamento(self.grafo.entradas[b.id])
            if pontos_a != pontos_b:
                return pontos_a > pontos_b
            return a.usuario <= b.usuario
        return MergeSort.ordenar(self.usuarios, melhor)
