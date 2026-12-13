#!/usr/bin/env python3
# 第24階段隔離研究：群組預配置；保留 V11 核心及稽核。
import argparse
import hashlib
import re
from pathlib import Path

LOCKS = {
    'packed': 'f5478b4a4b9ea92d3ee9881e3a1bd82764eb63b4aa84c9b1ab33eeefd54553a9',
    'array': 'e2026d548b4e4770faef9d4554f5d6bc2baa3ebb4a13d6d37bd4c2c5aad09e0c',
}


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError('來源標記不唯一：' + old)
    return s.replace(old, new, 1)


def group(body, nw):
    # 係數、累積係數及所有偏移統一使用字組單位。
    # 每群組每個係數至多為全部向量數 4^15；因 m<=15、總和<=60，(60/m)^m<=4^15。
    # 每層至多136群組；4倍位移、15次累加與其差值均遠小於 2^63。
    body = once(body, '            my @prefix=map {prefix_coeff($_,$n)} @$s;\n'
                '            my @oprefix=$open ? map {prefix_coeff($_,$n)} @{$open->{s}} : ();',
                f'''            my $same_off=$same ? $same->{{offset}}*{nw} : undef;
            my $close_off=$close ? $close->{{offset}}*{nw} : undef;
            my $open_off=$open ? $open->{{offset}}*{nw} : undef;
            my $single_off=$single ? $single->{{offset}}*{nw} : undef;
            my $has_open=defined $open_off;
            my $has_single=defined $single_off;
            my (@high,@opening,@base,@closing);
            my $stride=$sum+1;
            for my $i (0..$#$r) {{
                $base[$i]=$i*$stride;
                my $coef=$s->[$i+1];
                push @high, map {{($coef->[$_+1]//0)*{nw}}} 0..$sum;
                if ($has_open) {{
                    my $q=prefix_coeff($open->{{s}}[$i+1],$sum);
                    push @opening,map {{$q->[$_]*{nw}}} 0..$sum;
                }}
            }}
            if ($close) {{
                my $q=prefix_coeff($s->[1],$sum);
                @closing=map {{$q->[$_]*{nw}}} 0..$sum;
            }}''')
    body = once(body, 'my $coef=$s->[$i+1]; my $hi=$coef->[$remain+1]//0;',
                'my $key=$base[$i]+$remain; my $lo=$key-$v; my $hi=$high[$key];')
    body = once(body, f'$rel[$ne]=($same->{{offset}}+$bias+$hi)*{nw};',
                '$rel[$ne]=$same_off+$bias+$hi;')
    body = once(body, 'my $q=$prefix[1];\n                            '
                f'$rel[$ne]=($close->{{offset}}-($q->[$remain]-$q->[$rest]))*{nw};',
                '$rel[$ne]=$close_off-$closing[$remain]+$closing[$rest];')
    body = once(body, '$bias+=$hi-($coef->[$rest+1]//0);', '$bias+=$hi-$high[$lo];')
    body = once(body, 'if ($open) { my $q=$oprefix[$i+1]; $op+=$q->[$remain]-$q->[$rest] }',
                'if ($has_open) { $op+=$opening[$key]-$opening[$lo] }')
    body = once(body, f'if ($open) {{\n                        $rel[$ne]=($open->{{offset}}+$op-$rank)*{nw};',
                'if ($has_open) {\n                        $rel[$ne]=$open_off+$op-$source_rank;')
    body = once(body, f'}} elsif ($single) {{\n                        $rel[$ne]=($single->{{offset}}-$rank)*{nw};',
                '} elsif ($has_single) {\n                        $rel[$ne]=$single_off-$source_rank;')
    return body


def generate(src):
    pattern = re.compile(r'(?ms)^sub layer_([1-4])_([1-4]) \(.*?^}\n')
    out, count = pattern.subn(lambda m: group(m[0], int(m[1])), src)
    if count != 10:
        raise ValueError(f'專用迴圈數錯誤：{count}')
    return out


def main():
    ap=argparse.ArgumentParser(description='第24階段 V12 群組預配置產生器')
    ap.add_argument('mode',choices=LOCKS)
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    a=ap.parse_args()
    raw=a.source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=LOCKS[a.mode]:
        raise SystemExit('V11 來源 SHA256 不相符')
    if a.source.resolve()==a.output.resolve():
        raise SystemExit('禁止覆寫來源')
    a.output.write_bytes(generate(raw.decode('utf-8')).encode('utf-8'))


if __name__=='__main__':
    main()
