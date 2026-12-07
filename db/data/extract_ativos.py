"""Extrai a base reduzida de ativos e confirma sua integridade."""
import gzip
import hashlib
import os
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / 'CARREIRA_082025_reduzido.csv'
ARCHIVE = ROOT / 'CARREIRA_082025_reduzido.csv.gz'
EXPECTED = '91d622443da6679bb216b717d1eef03a55a5569a9c02d2cfd66e8982dc5576e5'


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    if OUTPUT.exists():
        if digest(OUTPUT) != EXPECTED:
            raise SystemExit('O arquivo reduzido existente é diferente; preserve-o e mova-o antes de continuar.')
        print(f'Arquivo de ativos já extraído e verificado: {OUTPUT}')
        return
    temporary = None
    try:
        with gzip.open(ARCHIVE, 'rb') as source, tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as target:
            temporary = Path(target.name)
            shutil.copyfileobj(source, target)
        if digest(temporary) != EXPECTED:
            raise SystemExit('Falha na verificação SHA-256 da base reduzida de ativos.')
        os.link(temporary, OUTPUT)  # Falha caso outro processo já tenha criado o destino.
        print(f'Base de ativos extraída e verificada: {OUTPUT}')
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


if __name__ == '__main__':
    main()
