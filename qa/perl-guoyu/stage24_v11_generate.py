#!/usr/bin/env python3
# 隔離研究：只接受已驗證的 V10 原始碼；產生靜態專用迴圈，不修改來源。
import argparse
import hashlib
from pathlib import Path

LOCKS = {
    'packed': '745248fe5697fde49db8145438f7ce53cbadba138af9066f04f975f30ecec9ef',
    'array': 'd8b70b6e093ab7f69170f42ce157dbc7044f40faf9d3ea2c3cfbf1606cb2b114',
}


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('來源標記不唯一：' + old[:100])
    return s.replace(old, new, 1)


def kernel(mode, nw, w, source, target, index):
    # 每狀態最多15條邊；每位累加及進位 < 15*10^17 < 2^63。
    names = ['a', 'b', 'c', 'd']
    lines = ['my ($a,$b,$c,$d)=(0,0,0,0);', 'for my $e (0..$ne-1) {',
             f'    my $i={index}+$rel[$e];']
    for k in range(nw):
        pos = '$i' + (f'+{k}' if k else '')
        read = f'vec({source},{pos},64)' if mode == 'packed' else f'{source}->[{pos}]'
        lines.append(f'    ${names[k]}+={read};')
    lines += ['}']
    for k in range(min(nw, 3)):
        a, b = names[k:k+2]
        lines.append(f'if (${a} >= $BASE) {{ my $q=${a}/$BASE; ${a}-=$q*$BASE; ${b}+=$q }}')
    # 上一位的進位可能傳入原先未使用的位；其最大值為14，不需要再次正規化。
    conditions = ['$d >= $BASE'] + [f'${n}' for n in names[w:]]
    lines.append('die "精確計數溢位\\n" if ' + ' || '.join(conditions) + ';')
    for k in range(w):
        pos = '$dst' + (f'+{k}' if k else '')
        write = f'vec({target},{pos},64)' if mode == 'packed' else f'{target}->[{pos}]'
        lines.append(f'{write}=${names[k]};')
    return '\n'.join(lines)


def generate(src, mode):
    prefix, rest = src.split('sub sum_edges (', 1)
    old_kernel, rest = rest.split('sub check_kernel ()', 1)
    check, rest = rest.split('sub count_layered (', 1)
    old_count, tail = rest.split('# 獨立參照：', 1)
    count = 'sub count_layered (' + old_count
    start = count.index('        for my $g ')
    end = count.index('        $next_words=$cur_words;')
    group = count[start:end]
    # 以每層固定的函式選擇，群組及狀態內不再分派寬度。
    pair_list = [(0, 1)] + [(n, w) for n in range(1, 5) for w in range(n, 5)]
    parts = [prefix]
    for nw, w in pair_list:
        if nw:
            # 測試與生產迴圈使用同一個產生器，避免兩套手寫加總核心。
            sa, ta = ('$$src', '$$out') if mode == 'packed' else ('$src', '$out')
            parts.append(f'sub kernel_{nw}_{w} ($src,$out,$ne,$dst,@rel) {{\n' +
                         kernel(mode, nw, w, sa, ta, '0') + '\n}\n')
        body = group
        body = once(body, '            my $width=$w->[$t];',
                    f'            my $dst=$pos*{w};\n            my $source_rank=0;')
        body = once(body, '                my $dst=$pos*$width;\n', '')
        old_call = ('sum_edges(\\$next_words,\\$cur_words,$next_width,$width,$rank,\\@rel,$ne,$dst);'
                    if mode == 'packed' else 'sum_edges($next_words,$cur_words,$next_width,$width,$rank,\\@rel,$ne,$dst);')
        if nw:
            for expr in ['$same->{offset}+$bias+$hi', '$close->{offset}-($q->[$remain]-$q->[$rest])',
                         '$open->{offset}+$op-$rank', '$single->{offset}-$rank']:
                body = once(body, '$rel[$ne]='+expr+';', f'$rel[$ne]=({expr})*{nw};')
            body = once(body, 'my $j=$rank+$rel[$e];', f'my $j=$rank+$rel[$e]/{nw};')
            body = once(body, old_call, kernel(mode,nw,w,'$next_words','$cur_words','$source_rank'))
        else:
            body = once(body, old_call, 'die "終端層不應有子狀態\\n";')
        body = once(body, '++$pos; ++$states;', f'++$pos; ++$states; $dst+={w}; $source_rank+={nw};')
        parts.append(f'sub layer_{nw}_{w} ($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words) {{\n'
                     'my ($states,$edges)=(0,0);\n'+body+'return ($states,$edges,$cur_words);\n}\n')
    table = ','.join(f'"{n},{w}"=>\\&layer_{n}_{w}' for n,w in pair_list)
    count = count[:start] + ('        my $layer=$layers{"$next_width,$w->[$t]"} // die "計數寬度錯誤\\n";\n'
        '        my ($ls,$le,$result)=$layer->($p,$n,$audit,$cap,$groups,$by,$t,$next_words,$cur_words);\n'
        '        $states+=$ls; $edges+=$le; $cur_words=$result;\n') + count[end:]
    # 釋放呼叫端的緊密字串參照，避免寫入時複製整層；以純量參照傳遞。
    if mode == 'packed':
        for i, part in enumerate(parts):
            if not part.startswith('sub layer_'):
                continue
            part = part.replace('vec($next_words,','vec($$next_words,').replace('vec($cur_words,','vec($$cur_words,')
            parts[i] = part
        count = count.replace('$t,$next_words,$cur_words);','$t,\\$next_words,\\$cur_words);').replace('$cur_words=$result;', '')
    parts.append('my %layers=(' + table + ');\n' + count)
    table = ','.join(f'"{n},{w}"=>\\&kernel_{n}_{w}' for n,w in pair_list if n)
    check = 'sub check_kernel ()' + check
    check = once(check, 'my @rel=0..$ne-1;', 'my @rel=map {$_*$nw} 0..$ne-1;')
    old_call = ('sum_edges(\\$src,\\$out,$nw,$w,0,\\@rel,$ne,0)'
                if mode == 'packed' else 'sum_edges(\\@in,\\@out,$nw,$w,0,\\@rel,$ne,0)')
    args = '\\$src,\\$out' if mode == 'packed' else '\\@in,\\@out'
    check = once(check, old_call, f'$kernels{{"$nw,$w"}}->({args},$ne,0,@rel)')
    parts.append('my %kernels=(' + table + ');\n' + check + '# 獨立參照：' + tail)
    return ''.join(parts)


def main():
    ap = argparse.ArgumentParser(description='第24階段固定寬度專用迴圈產生器')
    ap.add_argument('mode', choices=LOCKS)
    ap.add_argument('source', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    raw = args.source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != LOCKS[args.mode]:
        raise SystemExit('來源 SHA256 不相符')
    if args.source.resolve() == args.output.resolve():
        raise SystemExit('禁止覆寫來源')
    args.output.write_bytes(generate(raw.decode('utf-8'),args.mode).encode('utf-8'))


if __name__ == '__main__':
    main()
