"""Etapa 51: verificar a correção inclusiva nas teceduras aceites da etapa 49."""
from hashlib import sha256
from pathlib import Path
import sys

SHA49 = '61c3aba30993dfd990fdb0b384e90c15d3c829aa38272253920b34f0a0de1afe'
ESPERADO = (25, 47820, 446, 47374, 59)


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def teceduras(dados):
    exigir(sha256(dados).hexdigest() == SHA49, 'TSV da etapa 49 diferente do aceite')
    for linha in dados.decode('utf-8', 'strict').splitlines():
        campos = linha.split('\t')
        if campos[0] in ('ITEM', 'FLUXO'):
            yield list(map(int, campos[-1].split(',')))


def dias_mensais(meses):
    # A posição do dia dentro de cada grupo mensal dá o número correto.
    grupos = {}
    for posicao, mes in enumerate(meses, 1):
        grupos.setdefault(mes, []).append(posicao)
    dias = [0] * (len(meses)+1)
    for posicoes in grupos.values():
        for dia, posicao in enumerate(posicoes, 1):
            dias[posicao] = dia
    return dias


def auditar(caminho51, caminho49):
    origem = Path(caminho49).read_bytes()
    resultado = Path(caminho51).read_bytes()
    linhas = iter(resultado.decode('utf-8', 'strict').splitlines())
    casos = total = iguais = divergencias = 0
    for casos, meses in enumerate(teceduras(origem), 1):
        dias = dias_mensais(meses)
        for posicao, mes in enumerate(meses, 1):
            correto = dias[posicao]
            esperado = f'DIA\t{casos}\t{posicao}\t{mes}\t{posicao}\t{correto}'
            exigir(next(linhas, None) == esperado,
                   f'Dado inesperado no caso {casos}, posição {posicao}')
            total += 1
            if posicao == correto:
                iguais += 1
            else:
                divergencias += 1
    contagens = (casos, total, iguais, divergencias, 2*casos+9)
    exigir(contagens == ESPERADO, 'Contraste histórico fora do contrato')
    resumo = 'RESUMO\t' + '\t'.join(map(str, contagens))
    exigir(next(linhas, None) == resumo, 'Resumo ou número de alvos recusados incorreto')
    exigir(next(linhas, None) is None, 'Linhas excedentes após o resumo')
    print(f'Casos={casos} dias={total} coincidências={iguais} divergências={divergencias} '
          f'recusas_declaradas={2*casos+9}')
    print('DIAS_CORRETOS=47820 INESPERADOS=0')
    print('SHA256_TSV49=' + SHA49)
    print('SHA256_TSV51=' + sha256(resultado).hexdigest())
    print('ETAPA51_PATCH25_DELIMITADO_PASS')


if __name__ == '__main__':
    exigir(len(sys.argv) == 3, 'Indique os TSV das etapas 51 e 49, nesta ordem')
    auditar(sys.argv[1], sys.argv[2])
