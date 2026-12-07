import csv
import tempfile
import unittest
from pathlib import Path

from import_ativos import rows


class ActiveImportTest(unittest.TestCase):
    def test_header_mapping_uf_and_repeated_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'ativos.csv'
            with path.open('w', encoding='utf8', newline='') as output:
                writer = csv.writer(output, delimiter=';')
                writer.writerow(['Nome', 'CPF', 'Código da carreira', 'Descrição do cargo emprego', 'UF da UPAG de vinculação', 'Denominação do órgão de atuação'])
                writer.writerow(['Ana', '***', '1', 'Professora', 'RS', 'Universidade'])
                writer.writerow(['Ana', '***', '1', 'Professora', 'RS', 'Universidade'])
                writer.writerow(['', '***', '1', 'Professora', 'RS', 'Universidade'])
            stats = {'rejected': 0}
            found = list(rows(path, stats))
            self.assertEqual(len(found), 2)
            self.assertEqual((found[0][0], found[0][2], found[0][4], found[0][6], found[0][7]), ('Ana', 'Professora', 'Universidade', 'RS', 'ativo'))
            self.assertNotEqual(found[0][8], found[1][8])
            self.assertEqual(found, list(rows(path)))
            self.assertEqual(stats['rejected'], 1)

    def test_unexpected_header_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.csv'
            path.write_text('Nome;UF\nAna;RS\n', encoding='utf8')
            with self.assertRaises(ValueError):
                list(rows(path))
