/**
 * Mode « liste d'attente » : la page d'accueil et l'onboarding affichent un
 * formulaire au lieu de créer un compte. Les inscriptions partent par e-mail
 * (Resend, depuis le site lui-même) : ni l'API ni la base ne sont sollicitées.
 *
 * Activé par NEXT_PUBLIC_WAITLIST=1, lu AU BUILD : changer la variable sur
 * Vercel demande un redéploiement.
 */
export const WAITLIST_MODE = process.env.NEXT_PUBLIC_WAITLIST === "1";

export const OBJECTIFS = ["Alternance", "Stage", "Premier emploi (CDI / CDD)", "Autre"] as const;
