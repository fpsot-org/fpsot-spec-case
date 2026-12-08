# language: fr
# SPDX-License-Identifier: Community-Spec-1.0
# Scénarios de la spécification FPSOT sur le traitement des affaires (CAS-124), sur les fichiers
# synthétiques de examples/. Chaque scénario indique ses dates, ses états et ses numéros, et la
# version anglaise contient les mêmes étapes avec les mêmes valeurs entre guillemets (TST-032).
Fonctionnalité: Tenir l’affaire que traite un organisme public, de son ouverture à sa fermeture

  @CAS-066 @CAS-013 @CAS-075 @CAS-034
  Scénario: Un permis d’embarcation de plaisance est annulé après un préavis et 30 jours pour présenter des observations
    Étant donné le type d’affaire "pleasure-craft-license-cancellation" version "1.0.0" sous le profil "ca-federal"
    Et l’affaire "7KQ2-M9PX-X" ouverte d’office le "2026-10-26T14:00:00Z"
    Quand l’organisme envoie un préavis avec le rapport "E-1" et l’extrait du registre "E-2" le "2026-11-02T15:00:00Z"
    Alors le décompte "representations" commence, et une personne fixe son échéance au "2026-12-02" parce que le calendrier "ca-federal-national" est incomplet
    Quand le titulaire du permis envoie ses observations "E-4" le "2026-11-20T18:30:00Z"
    Et le décompte expire le "2026-12-03T05:00:00Z" avec l’effet "none"
    Alors l’enregistrement de décision est lié à l’affaire le "2026-12-04T15:00:00Z" en s’appuyant sur "E-1", "E-2" et "E-4"
    Et la décision est défavorable, puisque son issue "cancelled" n’est pas une acceptation totale
    Et l’affaire est fermée avec le motif "decided" et l’avis "E-5"

  @CAS-040 @CAS-062 @CAS-064 @CAS-057
  Scénario: Une demande ouvre une affaire, et une demande de renseignements suspend son décompte
    Étant donné la demande "H3XW-7R5D-K" qui a ouvert l’affaire "Q4TN-8V2C-2" le "2026-10-05T13:00:00Z"
    Et le décompte "case-assessment" de 60 jours sur le calendrier "ca-qc", pendant que le dossier garde son propre décompte "decision-standard"
    Quand l’organisme ouvre une demande de renseignements le "2026-10-15T14:00:00Z" et envoie l’avis "P-2" par "email"
    Alors le décompte est "suspended" avec le motif "information-requested"
    Quand la personne demanderesse répond le "2026-10-29T15:00:00Z"
    Alors le décompte reprend, et son échéance passe du "2026-12-04" au "2026-12-18"
    Et la personne demanderesse voit l’étiquette "in-progress" avec la date prévue "2026-12-18" du décompte du dossier

  @CAS-091 @CAS-093 @CAS-094 @CAS-095 @CAS-097 @CAS-098 @CAS-054
  Scénario: Un tribunal entend une affaire à huis clos, avec interprétation, un ajournement et un enregistrement sonore
    Étant donné l’affaire "R8VK-3T6A-5" sous la politique d’audience "taq-hearing", dont les audiences sont "public" par défaut
    Et le membre "membre-0044" déclare une récusation le "2026-10-08T13:00:00Z", et "membre-0158" prend l’affaire
    Quand le membre ordonne l’audience "in-camera" le "2026-10-28T13:35:00Z"
    Et la première séance est ajournée avec le motif "witness-unavailable"
    Et la deuxième séance se tient le "2026-11-12T14:00:00Z" avec interprétation de "en" vers "fr"
    Alors l’audience est "private", et son enregistrement "T-5" est une pièce
    Et la décision du "2026-11-30T15:00:00Z" mentionne l’ordonnance

  @CAS-056 @CAS-101 @CAS-102
  Scénario: Une affaire de révision refuse le membre qui a pris la décision en cause
    Étant donné l’affaire fermée "M2HD-9K4F-=" tranchée par "membre-0158" le "2026-09-15T14:00:00Z"
    Quand la personne demanderesse en demande la révision le "2026-11-19T20:00:00Z"
    Alors une nouvelle affaire "W5PJ-2N7B-P" s’ouvre avec un lien "revision-of" vers la décision en cause
    Et l’affectation de "membre-0158" est refusée pour le motif "took-part-in-decision-under-review"
    Et "membre-0233" prend l’affaire, pendant que l’affaire d’origine reste "closed"
    Et ni "membre-0158" ni "membre-0377", que nomme l’enregistrement de décision, ne peuvent agir sur la nouvelle affaire

  @CAS-065 @CAS-013
  Scénario: Un décompte de silence de type français expire avec une acceptation implicite, à titre de comparaison
    Étant donné l’affaire "F7NC-4X9M-9" sous le profil de comparaison "fr-comparison"
    Et le décompte "silence" de "P2M", dont une personne fixe l’échéance au "2026-11-07"
    Quand le décompte expire le "2026-11-07T23:00:00Z"
    Alors l’événement indique l’effet "deemed-acceptance", et ne contient aucune décision
    Et le personnel lie l’enregistrement de décision que l’organisme a pris le "2026-11-10T09:00:00Z"

  @CAS-074 @CAS-073 @CAS-115 @CAS-116
  Scénario: Une pièce caviardée va à un tiers, et une préservation bloque l’élimination
    Étant donné l’affaire fermée "K6TR-3W8E-3" dont le calendrier permet l’élimination à partir du "2026-12-01"
    Quand une demande d’accès place une préservation "access-request" le "2026-11-15T14:00:00Z"
    Et le personnel communique la déclaration du témoin "C-2" dans une version avec le caviardage "third-party-personal-information"
    Alors la version originale de "C-2" reste au dossier
    Et l’affaire n’est pas éliminée tant que la préservation est ouverte

  @CAS-106 @CAS-105 @CAS-101 @CAS-035
  Scénario: Une révision en lot ouvre une tâche de révision pour chaque affaire que touche une version de règles fautive
    Étant donné trois affaires touchées par la version de règles "example-benefit-rules-2026.03"
    Et les affaires "A1B2-C3D4-0" et "E5F6-G7H8-V" ont été tranchées, et l’affaire "J9K0-M1N2-K" a été fermée avec le motif "no-further-action"
    Quand l’organisme ouvre une révision en lot le "2026-12-01T14:00:00Z"
    Alors les affaires tranchées restent "closed", et les nouvelles affaires "P8RW-4KDA-H" et "T3MV-9QHX-W" s’ouvrent avec un lien "reconsideration-of"
    Et l’affaire "J9K0-M1N2-K" est rouverte avec le motif "batch-review" et garde sa fermeture
    Et chaque affaire trouvée reçoit sa propre tâche "review-decision"

  @CAS-038 @CAS-037
  Scénario: Une affaire que rien ne fait avancer est signalée en souffrance, et un nouveau titulaire met fin à cette situation
    Étant donné l’affaire "S4QD-8N2T-R" sans tâche ouverte ni décompte en cours
    Alors elle porte le signalement "stalled"
    Étant donné l’affaire "V7XQ-1P5Z-X" signalée "stalled" dans la file "renouvellements"
    Quand la cheffe d’équipe la confie à "agent-renouvellement-0450" le "2026-11-25T14:00:00Z" avec le motif "reassigned-after-stall"
    Et une tâche "assess-renewal" s’ouvre
    Alors le signalement est levé le "2026-11-25T14:05:00Z"

  @CAS-038 @CAS-083 @CAS-062
  Scénario: Une demande de renseignements dans une affaire ouverte d’office reste sans réponse
    Étant donné l’affaire "N3KD-7WQ2-W" ouverte d’office le "2026-10-13T13:00:00Z"
    Quand l’organisme ouvre la tâche "request-information" avec la demande "I-1" le "2026-10-16T14:00:00Z"
    Alors le décompte "inspection-standard" est "suspended" avec la cause "request"
    Quand le décompte "information-response" expire le "2026-11-03T05:00:00Z" sans réponse
    Alors l’affaire porte le signalement "stalled", même si sa tâche est encore ouverte

  @CAS-110 @CAS-111
  Scénario: Une lecture par un membre du personnel sans rôle laisse un événement d’accès, et une affaire cachée répond 404
    Étant donné l’affaire "K6TR-3W8E-3" et le membre du personnel "agent-plaintes-0999", qui n’y tient aucun rôle
    Quand ce membre du personnel lit l’affaire pour la finalité "quality-review"
    Alors un événement d’accès consigne la finalité "quality-review" et l’indicateur "holdsRoleOnCase" à "false"
    Quand un appelant qui ne peut connaître l’existence de l’affaire la demande
    Alors le service répond "404 Not Found", et jamais "403 Forbidden"
