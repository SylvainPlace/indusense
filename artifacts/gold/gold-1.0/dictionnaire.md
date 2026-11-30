# Dictionnaire gold-1.0

Une ligne par machine et heure de décision UTC. Les entrées reposent sur les heures strictement antérieures à la décision. Les colonnes d’audit, de partition et de provenance restent hors du modèle.

| Colonne | Type PostgreSQL | Rôle | Définition |
| --- | --- | --- | --- |
| `machine_id` | `TEXT NOT NULL` | Clé | Identifiant de la machine. |
| `decision_utc` | `TIMESTAMPTZ NOT NULL` | Clé | Heure de décision en UTC. |
| `heure_utc` | `SMALLINT` | Entrée | Heure UTC de la décision, de 0 à 23. |
| `jour_semaine_utc` | `SMALLINT` | Entrée | Jour UTC de la décision, de 0 (lundi) à 6. |
| `releves_6h` | `SMALLINT` | Entrée | Nombre de relevés présents sur les 6 heures précédentes. |
| `pieces_total_6h` | `BIGINT` | Entrée | Somme des compteurs sur 6 h, disponible si la fenêtre est complète. |
| `releves_24h` | `SMALLINT` | Entrée | Nombre de relevés présents sur les 24 heures précédentes. |
| `pieces_total_24h` | `BIGINT` | Entrée | Somme des compteurs sur 24 h, disponible si la fenêtre est complète. |
| `temperature_c_h1` | `DOUBLE PRECISION` | Entrée | Valeur observée à t−1 h, en °C. |
| `temperature_c_age_h` | `INTEGER` | Entrée | Âge en heures de la dernière valeur observée. |
| `temperature_c_n_6h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 6 heures précédentes. |
| `temperature_c_n_24h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 24 heures précédentes. |
| `temperature_c_delta_1h` | `DOUBLE PRECISION` | Entrée | Différence entre t−1 h et t−2 h, en °C. |
| `temperature_c_moyenne_6h` | `DOUBLE PRECISION` | Entrée | Moyenne sur 6 h avec au moins 3 valeurs, en °C. |
| `temperature_c_ecart_type_6h` | `DOUBLE PRECISION` | Entrée | Écart-type sur 6 h avec au moins 3 valeurs, en °C. |
| `temperature_c_min_24h` | `DOUBLE PRECISION` | Entrée | Minimum sur 24 h avec au moins 12 valeurs, en °C. |
| `temperature_c_max_24h` | `DOUBLE PRECISION` | Entrée | Maximum sur 24 h avec au moins 12 valeurs, en °C. |
| `pressure_bar_h1` | `DOUBLE PRECISION` | Entrée | Valeur observée à t−1 h, en bar. |
| `pressure_bar_age_h` | `INTEGER` | Entrée | Âge en heures de la dernière valeur observée. |
| `pressure_bar_n_6h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 6 heures précédentes. |
| `pressure_bar_n_24h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 24 heures précédentes. |
| `pressure_bar_delta_1h` | `DOUBLE PRECISION` | Entrée | Différence entre t−1 h et t−2 h, en bar. |
| `pressure_bar_moyenne_6h` | `DOUBLE PRECISION` | Entrée | Moyenne sur 6 h avec au moins 3 valeurs, en bar. |
| `pressure_bar_ecart_type_6h` | `DOUBLE PRECISION` | Entrée | Écart-type sur 6 h avec au moins 3 valeurs, en bar. |
| `pressure_bar_min_24h` | `DOUBLE PRECISION` | Entrée | Minimum sur 24 h avec au moins 12 valeurs, en bar. |
| `pressure_bar_max_24h` | `DOUBLE PRECISION` | Entrée | Maximum sur 24 h avec au moins 12 valeurs, en bar. |
| `voltage_mean_v_h1` | `DOUBLE PRECISION` | Entrée | Valeur observée à t−1 h, en V. |
| `voltage_mean_v_age_h` | `INTEGER` | Entrée | Âge en heures de la dernière valeur observée. |
| `voltage_mean_v_n_6h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 6 heures précédentes. |
| `voltage_mean_v_n_24h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 24 heures précédentes. |
| `voltage_mean_v_delta_1h` | `DOUBLE PRECISION` | Entrée | Différence entre t−1 h et t−2 h, en V. |
| `voltage_mean_v_moyenne_6h` | `DOUBLE PRECISION` | Entrée | Moyenne sur 6 h avec au moins 3 valeurs, en V. |
| `voltage_mean_v_ecart_type_6h` | `DOUBLE PRECISION` | Entrée | Écart-type sur 6 h avec au moins 3 valeurs, en V. |
| `voltage_mean_v_min_24h` | `DOUBLE PRECISION` | Entrée | Minimum sur 24 h avec au moins 12 valeurs, en V. |
| `voltage_mean_v_max_24h` | `DOUBLE PRECISION` | Entrée | Maximum sur 24 h avec au moins 12 valeurs, en V. |
| `rotation_mean_rpm_h1` | `DOUBLE PRECISION` | Entrée | Valeur observée à t−1 h, en tr/min. |
| `rotation_mean_rpm_age_h` | `INTEGER` | Entrée | Âge en heures de la dernière valeur observée. |
| `rotation_mean_rpm_n_6h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 6 heures précédentes. |
| `rotation_mean_rpm_n_24h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 24 heures précédentes. |
| `rotation_mean_rpm_delta_1h` | `DOUBLE PRECISION` | Entrée | Différence entre t−1 h et t−2 h, en tr/min. |
| `rotation_mean_rpm_moyenne_6h` | `DOUBLE PRECISION` | Entrée | Moyenne sur 6 h avec au moins 3 valeurs, en tr/min. |
| `rotation_mean_rpm_ecart_type_6h` | `DOUBLE PRECISION` | Entrée | Écart-type sur 6 h avec au moins 3 valeurs, en tr/min. |
| `rotation_mean_rpm_min_24h` | `DOUBLE PRECISION` | Entrée | Minimum sur 24 h avec au moins 12 valeurs, en tr/min. |
| `rotation_mean_rpm_max_24h` | `DOUBLE PRECISION` | Entrée | Maximum sur 24 h avec au moins 12 valeurs, en tr/min. |
| `pieces_produced_h1` | `BIGINT` | Entrée | Valeur observée à t−1 h, en pièces. |
| `pieces_produced_age_h` | `INTEGER` | Entrée | Âge en heures de la dernière valeur observée. |
| `pieces_produced_n_6h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 6 heures précédentes. |
| `pieces_produced_n_24h` | `SMALLINT` | Entrée | Nombre de valeurs présentes sur les 24 heures précédentes. |
| `arret_urgence_declare_24h` | `SMALLINT` | Cible | Déclaration d’arrêt dans les 24 h suivantes. NULL si inconnue. |
| `statut_cible` | `TEXT NOT NULL` | Audit | positive, négative ou inconnue. |
| `fin_horizon_utc` | `TIMESTAMPTZ NOT NULL` | Audit | Borne de fin inclusive de l’horizon cible. |
| `incident_id_declaration` | `TEXT` | Audit | Identifiant de la première déclaration correspondante. |
| `saisie_declaration_utc` | `TIMESTAMPTZ` | Audit | Heure de saisie de la déclaration correspondante. |
| `motif_cible` | `TEXT NOT NULL` | Audit | Raison de l’étiquette ou de son absence. |
| `partition_calendaire` | `TEXT NOT NULL` | Partition | Jeu d’origine selon la date de décision. |
| `purge_frontiere` | `BOOLEAN NOT NULL` | Partition | Décision dans les 24 h qui précèdent une coupe. |
| `jeu_supervise` | `TEXT` | Partition | Jeu utilisable en supervisé, NULL si la ligne est exclue. |
| `motif_partition` | `TEXT NOT NULL` | Partition | Raison de la conservation ou de l’exclusion. |
| `bronze_run_id` | `UUID NOT NULL` | Provenance | Lot Bronze de télémétrie utilisé par machine. |
