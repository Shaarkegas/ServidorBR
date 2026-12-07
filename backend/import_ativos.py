"""Importa a publicação oficial Carreiras/Cargos em uma transação."""
import argparse
import csv
import hashlib
import os
import time
from collections import defaultdict
import psycopg

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
if not DATABASE_URL:
    raise SystemExit("Defina a variável de ambiente DATABASE_URL antes de rodar o import_ativos.py.")
from etl import detect_encoding, key, norm

VALID_UF = set('AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RO RR RS SC SP SE TO'.split())
REQUIRED = ('NOME', 'DESCRICAODOCARGOEMPREGO', 'UFDAUPAGDEVINCULACAO', 'DENOMINACAODOORGAODEATUACAO')


def rows(path, stats=None):
    if stats is None:
        stats = {"rejected": 0}
    with open(path, encoding=detect_encoding(path), newline='') as source:
        reader = csv.reader(source, delimiter=';')
        header = next(reader)
        columns = [key(value) for value in header]
        if any(columns.count(name) != 1 for name in REQUIRED):
            raise ValueError('Cabeçalho de Carreiras/Cargos incompatível ou ambíguo.')
        indexes = [columns.index(name) for name in REQUIRED]
        counts = defaultdict(int)
        for row in reader:
            if len(row) <= max(indexes):
                raise ValueError('Linha incompleta no arquivo de ativos.')
            nome, cargo, uf, orgao = (row[i].strip() for i in indexes)
            uf = uf.upper()
            if not nome:
                stats['rejected'] += 1
                continue
            if uf and uf not in VALID_UF:
                raise ValueError('Linha com UF inválida; importação cancelada.')
            identity = '\x1f'.join((os.path.basename(path), nome, cargo, uf, orgao))
            counts[identity] += 1
            material = identity if counts[identity] == 1 else f'{identity}\x1fduplicate\x1f{counts[identity]}'
            digest = hashlib.sha256(material.encode('utf8')).hexdigest()
            yield (nome, norm(nome), cargo or None, norm(cargo), orgao or None,
                   norm(orgao), uf or None, 'ativo', digest, os.path.basename(path))


def import_active(path):
    start = time.perf_counter()
    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute('CREATE TEMP TABLE active_stage (LIKE servidores INCLUDING DEFAULTS) ON COMMIT DROP')
            count = 0
            stats = {"rejected": 0}
            with cur.copy('COPY active_stage (nome,nome_norm,cargo,cargo_norm,orgao,orgao_norm,uf,situacao,source_hash,source_file) FROM STDIN') as copy:
                for row in rows(path, stats):
                    copy.write_row(row)
                    count += 1
            cur.execute('''INSERT INTO servidores (nome,nome_norm,cargo,cargo_norm,orgao,orgao_norm,uf,situacao,source_hash,source_file)
                SELECT nome,nome_norm,cargo,cargo_norm,orgao,orgao_norm,uf,situacao,source_hash,source_file FROM active_stage
                ON CONFLICT (source_hash) DO NOTHING''')
            inserted = cur.rowcount
    print(f'Lidos: {count + stats["rejected"]}; inseridos: {inserted}; duplicados: {count - inserted}; rejeitados: {stats["rejected"]}; tempo_s: {time.perf_counter()-start:.1f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_path')
    import_active(parser.parse_args().csv_path)
