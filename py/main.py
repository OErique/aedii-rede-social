"""Menu interativo da atividade de Rede Social de AED II."""

from datetime import datetime

import aedlib  # módulo de carga fornecido no projeto
from rede_social import RedeSocial


AJUDA = """Comandos disponíveis:
  BUSCAR @usuario
  SUGERIR @usuario k
  COMUNIDADES
  POSTS_ENTRE AAAA-MM-DD AAAA-MM-DD
  TOP_SEGUIDOS k
  TOP_CURTIDOS k
  RANKING
  AJUDA
  SAIR"""


def inteiro_positivo(texto):
    """Converte k para inteiro maior ou igual a zero ou informa o erro."""
    try:
        valor = int(texto)
    except ValueError as erro:
        raise ValueError("k deve ser um número inteiro não negativo") from erro
    if valor < 0:
        raise ValueError("k deve ser um número inteiro não negativo")
    return valor


def data_valida(texto):
    """Confere data ISO real, inclusive dias e meses válidos."""
    try:
        data = datetime.strptime(texto, "%Y-%m-%d")
    except ValueError as erro:
        raise ValueError("data inválida; use AAAA-MM-DD") from erro
    if data.strftime("%Y-%m-%d") != texto:
        raise ValueError("data inválida; use AAAA-MM-DD")
    return texto


def executar(rede, texto):
    """Interpreta uma linha do menu e imprime o resultado da consulta."""
    partes = texto.split()
    if not partes:
        return True
    comando = partes[0].upper()
    if comando == "SAIR":
        return False
    if comando == "AJUDA":
        print(AJUDA)
    elif comando == "BUSCAR" and len(partes) == 2:
        usuario = rede.buscar(partes[1])
        if usuario is None:
            print("Usuário não encontrado.")
        else:
            print(f"{usuario.usuario} | {usuario.nome} | cadastro: {usuario.data_cadastro}")
            print(f"Segue: {len(rede.grafo.saidas[usuario.id])} | seguidores: {len(rede.grafo.entradas[usuario.id])} | posts: {usuario.posts}")
    elif comando == "SUGERIR" and len(partes) == 3:
        usuario = rede.buscar(partes[1])
        if usuario is None:
            print("Usuário não encontrado.")
        else:
            sugestoes = rede.sugerir(usuario, inteiro_positivo(partes[2]))
            print(f"Sugestões: {len(sugestoes)}")
            for candidato, comuns in sugestoes:
                print(f"{candidato.usuario} | {candidato.nome} | conexões em comum: {comuns}")
    elif comando == "COMUNIDADES" and len(partes) == 1:
        tamanhos, isolados = rede.comunidades()
        print(f"Comunidades: {len(tamanhos)} | isolados: {isolados}")
        print("Tamanhos (maior para menor): " + ", ".join(str(t) for t in tamanhos))
    elif comando == "POSTS_ENTRE" and len(partes) == 3:
        inicio, fim = data_valida(partes[1]), data_valida(partes[2])
        if inicio > fim:
            raise ValueError("a data inicial deve ser anterior ou igual à final")
        encontrados = rede.posts_entre(inicio, fim)
        print(f"Posts encontrados: {len(encontrados)}")
        for post in encontrados:
            print(f"{post.data} | {rede.por_id[post.autor].usuario} | {post.curtidas} curtidas | {post.texto}")
    elif comando == "TOP_SEGUIDOS" and len(partes) == 2:
        usuarios = rede.top_seguidos(inteiro_positivo(partes[1]))
        print(f"Top seguidos: {len(usuarios)}")
        for posicao, usuario in enumerate(usuarios, 1):
            print(f"{posicao}. {usuario.usuario} | {len(rede.grafo.entradas[usuario.id])} seguidores")
    elif comando == "TOP_CURTIDOS" and len(partes) == 2:
        posts = rede.top_curtidos(inteiro_positivo(partes[1]))
        print(f"Top curtidos: {len(posts)}")
        for posicao, post in enumerate(posts, 1):
            print(f"{posicao}. {post.curtidas} curtidas | {rede.por_id[post.autor].usuario} | {post.data} | {post.texto}")
    elif comando == "RANKING" and len(partes) == 1:
        ranking = rede.ranking()
        print(f"Ranking: {len(ranking)} usuários (mostrando 20)")
        for posicao, usuario in enumerate(ranking[:20], 1):
            print(f"{posicao}. {usuario.usuario} | {usuario.engajamento(rede.grafo.entradas[usuario.id])} pontos")
    else:
        print("Comando inválido. Digite AJUDA para ver os formatos.")
    return True


def main():
    """Carrega CSVs uma vez e atende comandos até SAIR ou fim da entrada."""
    usuarios, seguidores, posts = aedlib.social_carregar_dados()
    rede = RedeSocial(usuarios, seguidores, posts)
    print(f"Carregados: {len(usuarios)} usuários, {len(seguidores)} conexões, {len(posts)} posts.")
    print("Digite AJUDA para ver os comandos; SAIR para encerrar.")
    while True:
        try:
            texto = input("> ")
        except (EOFError, KeyboardInterrupt):
            print()
            break
        try:
            if not executar(rede, texto):
                break
        except ValueError as erro:
            print(f"Erro: {erro}")


if __name__ == "__main__":
    main()
