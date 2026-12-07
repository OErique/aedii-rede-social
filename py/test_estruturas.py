"""Testes das estruturas próprias e de casos de borda da rede."""

import unittest

import aedlib
from estruturas import ArvoreAVL, Grafo, HeapMax, MergeSort, TabelaHash
from rede_social import RedeSocial


class TesteEstruturas(unittest.TestCase):
    """Confere colisão, rotações, heap, componentes e consultas reais."""

    def test_hash_com_colisoes(self):
        tabela = TabelaHash(1)
        tabela.inserir("@ana", 1)
        tabela.inserir("@bia", 2)
        self.assertEqual(tabela.buscar("@ana"), 1)
        self.assertEqual(tabela.buscar("@bia"), 2)
        self.assertIsNone(tabela.buscar("@caio"))

    def test_heap_e_merge_sort(self):
        heap = HeapMax(lambda a, b: a > b)
        for numero in [3, 1, 8, 5, 2]:
            heap.inserir(numero)
        self.assertEqual([heap.retirar() for _ in range(5)], [8, 5, 3, 2, 1])
        self.assertIsNone(heap.retirar())
        self.assertEqual(MergeSort.ordenar([3, 1, 8, 5, 2], lambda a, b: a >= b), [8, 5, 3, 2, 1])

    def test_avl_rotacoes_e_intervalo(self):
        for datas in (["03", "02", "01"], ["01", "02", "03"],
                      ["03", "01", "02"], ["01", "03", "02"]):
            arvore = ArvoreAVL()
            for data in datas:
                arvore.inserir(data, data)
            self.assertEqual(arvore.raiz.data, "02")
            self.assertEqual(arvore.entre("01", "02"), ["01", "02"])
            self.assertEqual(arvore.entre("04", "05"), [])
        arvore.inserir("02", "segundo post")
        self.assertEqual(arvore.entre("02", "02"), ["02", "segundo post"])

    def test_componentes_e_isolado(self):
        grafo = Grafo(4)
        grafo.adicionar(1, 2)
        grafo.adicionar(3, 2)
        tamanhos, isolados = grafo.comunidades([1, 2, 3, 4])
        self.assertEqual(tamanhos, [3, 1])
        self.assertEqual(isolados, 1)

    def test_csvs_reais(self):
        rede = RedeSocial(*aedlib.social_carregar_dados())
        self.assertIsNone(rede.buscar("@nao_existe"))
        usuario = rede.buscar("@henrique_nascimento")
        self.assertEqual((len(rede.grafo.saidas[usuario.id]),
                          len(rede.grafo.entradas[usuario.id]), usuario.posts), (10, 12, 8))
        sugestoes = rede.sugerir(usuario, 10000)
        for candidato, comuns in sugestoes:
            self.assertNotEqual(candidato.id, usuario.id)
            self.assertNotIn(candidato.id, rede.grafo.saidas[usuario.id])
            self.assertGreater(comuns, 0)
        tamanhos, isolados = rede.comunidades()
        self.assertEqual((len(tamanhos), isolados), (76, 58))
        self.assertEqual(rede.sugerir(rede.buscar("@mariana_gomes"), 10000), [])
        self.assertEqual(len(rede.posts_entre("2025-09-01", "2025-09-01")), 23)
        self.assertEqual(rede.posts_entre("2024-01-01", "2024-12-31"), [])
        posts_no_intervalo = rede.posts_entre("2025-09-01", "2025-09-30")
        self.assertTrue(all("2025-09-01" <= post.data <= "2025-09-30"
                            for post in posts_no_intervalo))
        self.assertTrue(all(posts_no_intervalo[i - 1].data <= posts_no_intervalo[i].data
                            for i in range(1, len(posts_no_intervalo))))
        top_seguidos = rede.top_seguidos(3)
        self.assertEqual([(usuario.usuario, len(rede.grafo.entradas[usuario.id]))
                          for usuario in top_seguidos],
                         [("@nicolas_mendes", 110), ("@mariana_costa", 109),
                          ("@renata_pinto", 109)])
        self.assertEqual([post.curtidas for post in rede.top_curtidos(3)],
                         [2988, 1274, 789])
        self.assertEqual(len(rede.top_seguidos(3000)), 2000)
        self.assertEqual(len(rede.top_curtidos(30000)), 20000)
        ranking = rede.ranking()
        self.assertEqual((len(ranking), ranking[0].usuario), (2000, "@zeca_pinto"))
        for i in range(1, len(ranking)):
            anterior, atual = ranking[i - 1], ranking[i]
            pa = anterior.engajamento(rede.grafo.entradas[anterior.id])
            pb = atual.engajamento(rede.grafo.entradas[atual.id])
            self.assertTrue(pa > pb or (pa == pb and anterior.usuario <= atual.usuario))


if __name__ == "__main__":
    unittest.main()
