"""Auditoria parcial da etapa 55, sem consultar a implementação Pascal."""
from hashlib import sha256
from pathlib import Path
import sys

from stage54_integracao_oracle import F, ano, portao, posicao, referencia


A = (-15055688, -15061829)
B = (F, F)
D = (F+3, F)
LIMITE_PORTAO = -4096
LIMITE_PASSOS = 1024


def fronteira():
    """Reconstruir anos anteriores enquanto a lista de candidatos for completa."""
    abertura, fecho = ano(F, 5000)
    for passos in range(LIMITE_PASSOS):
        fim = portao(abertura)
        opcoes = []
        # Ao procurar em ordem decrescente dos índices, as durações crescem.
        # A sondagem histórica vai até ultrapassar 5781. Só as durações
        # normativas de 252 a 5778 com seis intervalos podem ser escolhidas.
        for i in range(abertura-1, LIMITE_PORTAO-1, -1):
            dias = fim-portao(i)
            if dias > 5781:
                break
            if abertura-i >= 6 and 252 <= dias <= 5778:
                opcoes.append(i)
        else:
            # O próximo índice seria -4097. Até a distância máxima de 963
            # ainda deixaria esse portão na família, sem ser preciso lê-lo.
            assert i == LIMITE_PORTAO
            assert fim-portao(i)+963 <= 5778
            assert opcoes == [-4094, -4095, -4096]
            assert (5000-passos, passos, abertura, fecho) == (4520, 480, -4088, -4078)
            assert (fim, portao(fecho), portao(i)) == (-17092257, -17088845, -17095814)
            return 5000-passos, passos, fim, i, portao(i)
        assert opcoes
        escolha = posicao(F, fim, 1, 12, len(opcoes))
        abertura, fecho = opcoes[escolha], abertura
    raise AssertionError('Atingido o limite de passos antes do limite dos portões')


def casos():
    primeiro = portao(ano(D[0], 5000)[0])+1
    # Par de dias, recuperações concluídas, registo do percurso, acerto de cache.
    return (
        (A, 1, 1, 0), (A, 0, 0, 1), (A, 1, 0, 1),
        (A, 2, 1, 1), (A, 3, 0, 1), (A, 0, 1, 1),
        ((A[0], A[1]+1), 0, 1, 1),
        (B, 0, 0, 0), (D, 0, 1, 0), (B, 0, 1, 0),
        (A, 0, 0, 1), (D, 0, 0, 0),
        ((D[0], D[1]+1), 0, 1, 1), ((D[0], primeiro), 0, 1, 1),
    )


def previsao():
    cache = {}
    linhas = []
    for i, ((c, t), recuperacoes, registar, acerto) in enumerate(casos(), 1):
        numero, costeleta, dc, mes, dm, palpite = referencia(c, t)
        abertura, fecho = ano(c, numero)
        guarda = (c, portao(abertura), portao(fecho))
        assert guarda[1] < t <= guarda[2]
        assert palpite == t-guarda[1]
        # Cada número de ano tem uma só entrada. Uma construção confirmada
        # substitui a guarda anterior mesmo se o número do ano não mudar.
        assert int(cache.get(numero) == guarda) == acerto
        cache[numero] = guarda
        linha = ('DATA', i, c, t, numero, costeleta, dc, mes, dm,
                 acerto, palpite, recuperacoes, registar)
        linhas.append('\t'.join(map(str, linha)))
    assert len(linhas) == 14 and set(cache) == {4999, 5000}
    # As exceções e os controlos internos são verificados pela sonda.
    linhas.append('RESUMO\t14\t2\t58\t58\t720\t64')
    return ('\n'.join(linhas)+'\n').encode('ascii')


def verificar(recebido, previsto):
    # Comparação de bytes inclui colunas, sinais, ordem, LF final e ausência
    # de cabeçalhos, linhas vazias ou conteúdo depois do resumo.
    if recebido != previsto:
        limite = min(len(recebido), len(previsto))
        ponto = next((i for i in range(limite) if recebido[i] != previsto[i]), limite)
        linha = previsto.count(b'\n', 0, ponto)+1
        raise AssertionError(f'Divergência na linha {linha}, posição de byte {ponto+1}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('A auditoria exige asserções ativas')
    if len(sys.argv) != 2:
        raise SystemExit('Indicar o caminho do TSV da etapa 55')
    recebido = Path(sys.argv[1]).read_bytes()
    verificar(recebido, previsao())
    numero, passos, alvo, indice, dia = fronteira()
    matriz = casos()
    acertos = sum(x[3] for x in matriz)
    recuperacoes = sum(x[1] for x in matriz)
    print(f'CASOS={len(matriz)} CAMPOS={5*len(matriz)} PALPITES={len(matriz)} '
          f'ACERTOS_CACHE={acertos} AUSENCIAS={len(matriz)-acertos} '
          f'RECUPERACOES={recuperacoes} PERCURSOS={sum(x[2] for x in matriz)}')
    print(f'ULTIMO_ANO_ACESSIVEL={numero} RECUOS={passos} '
          f'PRIMEIRO_ALVO_INATINGIVEL={alvo} PORTAO_MINIMO={indice} '
          f'DIA_PORTAO_MINIMO={dia} INDICE_NECESSARIO={indice-1}')
    print(f'TSV_SHA256={sha256(recebido).hexdigest()}')
    print('ETAPA55_AUDITORIA_PARCIAL_PASS')
