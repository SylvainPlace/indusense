"""Publie et archive le jeu horaire Gold issu du notebook."""

import csv
import gzip
import json
import shutil
import subprocess
from collections import Counter
from io import TextIOWrapper
from pathlib import Path
from tempfile import TemporaryFile
from uuid import uuid4

import pandas as pd

from bronze import charger_psql, commande_psql, sha256_source

VERSION_GOLD = "gold-1.0"
TABLE_GOLD = "gold.ml_classification_features"
CIBLE_GOLD = "arret_urgence_declare_24h"
NOM_SNAPSHOT = "snapshot.csv.gz"
NOM_MANIFESTE_PARTITIONS = "manifeste_partitions.csv.gz"


def dictionnaire_gold() -> dict[str, tuple[str, str, str]]:
    colonnes = {
        "machine_id": ("TEXT NOT NULL", "Clé", "Identifiant de la machine."),
        "decision_utc": ("TIMESTAMPTZ NOT NULL", "Clé", "Heure de décision en UTC."),
        "heure_utc": ("SMALLINT", "Entrée", "Heure UTC de la décision, de 0 à 23."),
        "jour_semaine_utc": ("SMALLINT", "Entrée", "Jour UTC de la décision, de 0 (lundi) à 6."),
    }
    for fenetre in (6, 24):
        colonnes[f"releves_{fenetre}h"] = (
            "SMALLINT", "Entrée", f"Nombre de relevés présents sur les {fenetre} heures précédentes.",
        )
        colonnes[f"pieces_total_{fenetre}h"] = (
            "BIGINT", "Entrée", f"Somme des compteurs sur {fenetre} h, disponible si la fenêtre est complète.",
        )
    for mesure, unite in (
        ("temperature_c", "°C"), ("pressure_bar", "bar"), ("voltage_mean_v", "V"),
        ("rotation_mean_rpm", "tr/min"), ("pieces_produced", "pièces"),
    ):
        type_mesure = "BIGINT" if mesure == "pieces_produced" else "DOUBLE PRECISION"
        colonnes[f"{mesure}_h1"] = (type_mesure, "Entrée", f"Valeur observée à t−1 h, en {unite}.")
        colonnes[f"{mesure}_age_h"] = ("INTEGER", "Entrée", "Âge en heures de la dernière valeur observée.")
        for fenetre in (6, 24):
            colonnes[f"{mesure}_n_{fenetre}h"] = (
                "SMALLINT", "Entrée", f"Nombre de valeurs présentes sur les {fenetre} heures précédentes.",
            )
        if mesure != "pieces_produced":
            for suffixe, calcul in (
                ("delta_1h", "Différence entre t−1 h et t−2 h"),
                ("moyenne_6h", "Moyenne sur 6 h avec au moins 3 valeurs"),
                ("ecart_type_6h", "Écart-type sur 6 h avec au moins 3 valeurs"),
                ("min_24h", "Minimum sur 24 h avec au moins 12 valeurs"),
                ("max_24h", "Maximum sur 24 h avec au moins 12 valeurs"),
            ):
                colonnes[f"{mesure}_{suffixe}"] = ("DOUBLE PRECISION", "Entrée", f"{calcul}, en {unite}.")
    colonnes.update({
        CIBLE_GOLD: ("SMALLINT", "Cible", "Déclaration d’arrêt dans les 24 h suivantes. NULL si inconnue."),
        "statut_cible": ("TEXT NOT NULL", "Audit", "positive, négative ou inconnue."),
        "fin_horizon_utc": ("TIMESTAMPTZ NOT NULL", "Audit", "Borne de fin inclusive de l’horizon cible."),
        "incident_id_declaration": ("TEXT", "Audit", "Identifiant de la première déclaration correspondante."),
        "saisie_declaration_utc": ("TIMESTAMPTZ", "Audit", "Heure de saisie de la déclaration correspondante."),
        "motif_cible": ("TEXT NOT NULL", "Audit", "Raison de l’étiquette ou de son absence."),
        "partition_calendaire": ("TEXT NOT NULL", "Partition", "Jeu d’origine selon la date de décision."),
        "purge_frontiere": ("BOOLEAN NOT NULL", "Partition", "Décision dans les 24 h qui précèdent une coupe."),
        "jeu_supervise": ("TEXT", "Partition", "Jeu utilisable en supervisé, NULL si la ligne est exclue."),
        "motif_partition": ("TEXT NOT NULL", "Partition", "Raison de la conservation ou de l’exclusion."),
        "bronze_run_id": ("UUID NOT NULL", "Provenance", "Lot Bronze de télémétrie utilisé par machine."),
    })
    return colonnes


def publier_gold(compose: Path, donnees: pd.DataFrame) -> None:
    """Remplace le snapshot PostgreSQL dans une transaction limitée au schéma Gold."""
    dictionnaire = dictionnaire_gold()
    if not donnees.columns.is_unique or set(donnees.columns) != dictionnaire.keys() or donnees.empty:
        raise ValueError("Le snapshot Gold est vide ou ses colonnes diffèrent du contrat.")
    types_entiers = {"SMALLINT", "INTEGER", "BIGINT"}
    donnees = donnees.astype({
        nom: "Int64" for nom, (type_sql, _, _) in dictionnaire.items() if type_sql in types_entiers
    })
    schema = ",\n    ".join(f'"{nom}" {spec[0]}' for nom, spec in dictionnaire.items())
    champs = ", ".join(f'"{nom}"' for nom in dictionnaire)
    entete = f"""
BEGIN;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE TABLE IF NOT EXISTS {TABLE_GOLD} (
    {schema},
    PRIMARY KEY (machine_id, decision_utc),
    CHECK (fin_horizon_utc = decision_utc + interval '24 hours'),
    CHECK (statut_cible IN ('positive', 'négative', 'inconnue')),
    CHECK ({CIBLE_GOLD} IS NOT DISTINCT FROM
           CASE statut_cible WHEN 'positive' THEN 1 WHEN 'négative' THEN 0 END),
    CHECK (partition_calendaire IN ('train', 'validation', 'test')),
    CHECK ((jeu_supervise IS NOT NULL) = ({CIBLE_GOLD} IS NOT NULL AND NOT purge_frontiere)),
    CHECK (jeu_supervise IS NULL OR jeu_supervise = partition_calendaire)
);
TRUNCATE TABLE {TABLE_GOLD};
COPY {TABLE_GOLD} ({champs}) FROM STDIN WITH (FORMAT CSV);
"""
    with TemporaryFile() as flux:
        flux.write(entete.encode("utf-8"))
        texte = TextIOWrapper(flux, encoding="utf-8", newline="")
        donnees.to_csv(texte, columns=list(dictionnaire), index=False, header=False, lineterminator="\n")
        texte.flush()
        texte.detach()
        flux.write(b"\\.\nCOMMIT;\n")
        flux.seek(0)
        charger_psql(compose, flux)


def exporter_snapshot_gold(compose: Path, destination: Path) -> None:
    """Extrait la table publiée dans un CSV compressé, ordonné et reproductible."""
    champs = ", ".join(f'"{nom}"' for nom in dictionnaire_gold())
    commande = (
        "BEGIN READ ONLY;\nSET LOCAL TIME ZONE 'UTC';\n"
        f"COPY (SELECT {champs} FROM {TABLE_GOLD} ORDER BY machine_id, decision_utc) "
        "TO STDOUT WITH (FORMAT CSV, HEADER);\nCOMMIT;\n"
    )
    with TemporaryFile() as extrait, destination.open("wb") as fichier:
        subprocess.run(commande_psql(compose, "-q"), input=commande.encode(), stdout=extrait, check=True)
        extrait.seek(0)
        with gzip.GzipFile(filename="", mode="wb", fileobj=fichier, mtime=0) as compresse:
            shutil.copyfileobj(extrait, compresse)


def exporter_partitions_gold(snapshot: Path, destination: Path) -> dict[str, dict]:
    champs = [
        "machine_id", "decision_utc", "fin_horizon_utc", "bronze_run_id", CIBLE_GOLD, "statut_cible",
        "partition_calendaire", "purge_frontiere", "jeu_supervise", "motif_partition",
    ]
    bilan = {jeu: Counter(lignes=0, positives=0, negatives=0, inconnues=0, purgees=0, supervisees=0)
             for jeu in ("train", "validation", "test")}
    with gzip.open(snapshot, "rt", encoding="utf-8", newline="") as source, destination.open("wb") as fichier:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fichier, mtime=0) as compresse:
            with TextIOWrapper(compresse, encoding="utf-8", newline="") as texte:
                lire = csv.DictReader(source)
                if lire.fieldnames != list(dictionnaire_gold()):
                    raise ValueError("Les colonnes du snapshot Gold diffèrent du dictionnaire.")
                ecrire = csv.DictWriter(texte, fieldnames=champs, lineterminator="\n")
                ecrire.writeheader()
                for ligne in lire:
                    ecrire.writerow({champ: ligne[champ] for champ in champs})
                    volume = bilan[ligne["partition_calendaire"]]
                    volume["lignes"] += 1
                    volume["inconnues"] += ligne["statut_cible"] == "inconnue"
                    volume["purgees"] += ligne["purge_frontiere"] == "t"
                    volume["supervisees"] += bool(ligne["jeu_supervise"])
                    volume["positives"] += bool(ligne["jeu_supervise"]) and ligne[CIBLE_GOLD] == "1"
                    volume["negatives"] += bool(ligne["jeu_supervise"]) and ligne[CIBLE_GOLD] == "0"
    return {jeu: dict(volume) for jeu, volume in bilan.items()}


def ecrire_artefacts_gold(compose: Path, dossier: Path, contexte: dict) -> dict:
    """Prépare l’archive complète avant de la déposer dans le répertoire versionné."""
    dossier.parent.mkdir(parents=True, exist_ok=True)
    staging = dossier.with_name(f".{dossier.name}-{uuid4().hex}")
    staging.mkdir()
    try:
        snapshot = staging / NOM_SNAPSHOT
        exporter_snapshot_gold(compose, snapshot)
        empreinte = sha256_source(snapshot)
        bilan = exporter_partitions_gold(snapshot, staging / NOM_MANIFESTE_PARTITIONS)
        rapport = {
            "version_gold": VERSION_GOLD, "table": TABLE_GOLD,
            "snapshot": NOM_SNAPSHOT, "sha256": empreinte,
            "manifeste_partitions": NOM_MANIFESTE_PARTITIONS, "partitions": bilan, **contexte,
        }
        (staging / f"{NOM_SNAPSHOT}.sha256").write_text(
            f"{empreinte}  {NOM_SNAPSHOT}\n", encoding="ascii", newline="\n",
        )
        (staging / "manifeste.json").write_text(
            json.dumps(rapport, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n",
        )
        dictionnaire = [
            f"# Dictionnaire {VERSION_GOLD}", "",
            "Une ligne par machine et heure de décision UTC. Les entrées reposent sur les heures strictement "
            "antérieures à la décision. Les colonnes d’audit, de partition et de provenance restent hors du modèle.",
            "", "| Colonne | Type PostgreSQL | Rôle | Définition |", "| --- | --- | --- | --- |",
        ]
        dictionnaire.extend(
            f"| `{nom}` | `{type_sql}` | {role} | {definition} |"
            for nom, (type_sql, role, definition) in dictionnaire_gold().items()
        )
        (staging / "dictionnaire.md").write_text("\n".join(dictionnaire) + "\n", encoding="utf-8", newline="\n")
        if dossier.exists():
            existants = {f.name: sha256_source(f) for f in dossier.iterdir() if f.is_file()}
            produits = {f.name: sha256_source(f) for f in staging.iterdir()}
            if existants != produits:
                raise FileExistsError(f"{dossier} contient un autre snapshot. Utilise une nouvelle version Gold.")
        else:
            staging.rename(dossier)
    finally:
        if staging.exists():
            for fichier in staging.iterdir():
                fichier.unlink()
            staging.rmdir()
    return rapport
