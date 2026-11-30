import csv
import gzip
import tempfile
import unittest
from pathlib import Path

from gold import CIBLE_GOLD, dictionnaire_gold, exporter_partitions_gold


class TestGold(unittest.TestCase):
    def test_manifeste_conserve_les_lignes_hors_supervision(self):
        colonnes = list(dictionnaire_gold())
        lignes = [
            ("1", "positive", "f", "train"),
            ("0", "négative", "t", ""),
            ("", "inconnue", "f", ""),
        ]
        with tempfile.TemporaryDirectory() as dossier:
            snapshot = Path(dossier) / "snapshot.csv.gz"
            manifeste = Path(dossier) / "manifeste.csv.gz"
            with gzip.open(snapshot, "wt", encoding="utf-8", newline="") as fichier:
                ecrire = csv.DictWriter(fichier, fieldnames=colonnes)
                ecrire.writeheader()
                for cible, statut, purge, jeu in lignes:
                    ecrire.writerow({
                        CIBLE_GOLD: cible, "statut_cible": statut, "purge_frontiere": purge,
                        "jeu_supervise": jeu, "partition_calendaire": "train",
                    })
            bilan = exporter_partitions_gold(snapshot, manifeste)
            with gzip.open(manifeste, "rt", encoding="utf-8", newline="") as fichier:
                sorties = list(csv.DictReader(fichier))

        self.assertEqual(bilan["train"], {
            "lignes": 3, "positives": 1, "negatives": 0, "inconnues": 1, "purgees": 1, "supervisees": 1,
        })
        self.assertEqual([
            (r[CIBLE_GOLD], r["statut_cible"], r["purge_frontiere"], r["jeu_supervise"]) for r in sorties
        ], lignes)
