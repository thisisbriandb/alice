-- Réduire la taille de la base sous le plafond du plan gratuit Supabase (0,5 Go).
--
-- À lancer dans l'éditeur SQL de Supabase, ÉTAPE PAR ÉTAPE (chaque bloc
-- séparément), après avoir déployé le correctif qui arrête d'écrire la copie
-- de la qualification dans les candidatures.
--
-- Rien n'est supprimé : on vide des colonnes qui ne servent plus.


-- ── 1. Où est la place ? (lecture seule) ─────────────────────────────────
SELECT relname AS table_name,
       pg_size_pretty(pg_total_relation_size(relid)) AS taille
FROM pg_catalog.pg_statio_user_tables
ORDER BY pg_total_relation_size(relid) DESC
LIMIT 10;


-- ── 2. Candidatures : retirer la copie de l'analyse de l'offre ───────────
-- Elle n'est lue nulle part : l'offre elle-même la garde.
UPDATE applications
SET metadata_json = metadata_json - 'qualification'
WHERE metadata_json ? 'qualification';


-- ── 3. Offres mortes : vider leur texte complet ──────────────────────────
-- Offres expirées ou fermées, revues par aucune collecte depuis 60 jours,
-- et liées à aucune candidature (un candidat garde toujours le texte des
-- offres de son historique). Si une source la republie, l'offre revient
-- sans texte tant que la source ne la modifie pas : Alice la note alors
-- sans les indices tirés du texte (langue, école).
UPDATE job_postings jp
SET description_raw = NULL
WHERE jp.status IN ('EXPIRED', 'CLOSED')
  AND jp.last_seen_at < now() - interval '60 days'
  AND jp.description_raw IS NOT NULL
  AND NOT EXISTS (SELECT 1 FROM applications a WHERE a.job_posting_id = jp.id);


-- ── 4. Rendre la place au disque ─────────────────────────────────────────
-- Un UPDATE ne réduit pas la taille : l'ancienne version des lignes reste
-- sur le disque. VACUUM FULL réécrit chaque table (elle est bloquée
-- pendant quelques secondes à quelques minutes). À lancer SEUL, une
-- commande à la fois.
VACUUM FULL applications;

VACUUM FULL job_postings;


-- ── 5. Vérifier ──────────────────────────────────────────────────────────
SELECT pg_size_pretty(pg_database_size(current_database())) AS taille_base;
