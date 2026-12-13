"""
Liste d'attente : quand l'accès est fermé, la page d'accueil recueille les
inscriptions et les transmet par e-mail. Aucune base : la route fonctionne
même quand Postgres est indisponible.

WAITLIST_TO (Railway) : l'adresse qui reçoit les inscriptions.
"""

import html
import logging
import re
from datetime import datetime
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.agents.notifications.mailer import Mail, deliver, send_mail
from app.config import settings
from app.ratelimit import limited

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/liste-attente", tags=["waitlist"])

OBJECTIFS = ("Alternance", "Stage", "Premier emploi (CDI / CDD)", "Autre")
_EMAIL_RE = re.compile(r"^[^\s@]{1,64}@[^\s@]{1,255}\.[^\s@]{2,}$")


class Inscription(BaseModel):
    email: str = Field(max_length=254)
    prenom: str = Field(default="", max_length=60)
    objectif: str = Field(default="", max_length=60)
    #: Champ invisible pour un humain : rempli, c'est un robot.
    site: str = Field(default="", max_length=200)


@router.post("", dependencies=[Depends(limited("waitlist", anonymous=5, user=5, overall=500))])
async def inscrire(body: Inscription) -> dict:
    if body.site:
        return {"ok": True}
    if not settings.waitlist_to:
        logger.error("Liste d'attente : WAITLIST_TO n'est pas renseigné")
        raise HTTPException(503, "La liste d'attente n'est pas encore ouverte.")

    email = body.email.strip().lower()
    if not _EMAIL_RE.match(email):
        raise HTTPException(400, "Adresse e-mail invalide.")
    prenom = body.prenom.strip()
    objectif = body.objectif if body.objectif in OBJECTIFS else "Non précisé"
    quand = datetime.now(ZoneInfo("Europe/Paris")).strftime("%d/%m/%Y %H:%M")

    sent = await send_mail(Mail(
        to=settings.waitlist_to,
        reply_to=email,
        subject=f"Liste d'attente : {prenom or email} ({objectif})",
        text=(f"Nouvelle inscription à la liste d'attente d'Alice\n\n"
              f"E-mail : {email}\nPrénom : {prenom or '—'}\nObjectif : {objectif}\nLe : {quand}\n"),
        html=(f"<p>Nouvelle inscription à la liste d'attente d'Alice</p>"
              f"<p><b>E-mail :</b> {html.escape(email)}<br>"
              f"<b>Prénom :</b> {html.escape(prenom) or '—'}<br>"
              f"<b>Objectif :</b> {html.escape(objectif)}<br><b>Le :</b> {quand}</p>"),
    ))
    if not sent.get("ok") or not sent.get("real"):
        logger.error("Liste d'attente : inscription de %s non transmise (%s)", email, sent.get("error"))
        raise HTTPException(502, "Inscription impossible pour le moment. Réessaie plus tard.")

    # Accusé de réception : s'il échoue, l'inscription est tout de même reçue.
    bonjour = f"Bonjour {prenom}," if prenom else "Bonjour,"
    corps = ("C'est noté : tu es sur la liste d'attente d'Alice. J'ouvre l'accès par vagues, "
             "pour que chaque candidat ait une Alice qui travaille vraiment pour lui. "
             "Je t'écris dès qu'une place se libère.")
    try:
        await deliver(
            email, "Tu es sur la liste d'attente d'Alice",
            html=f"<p>{html.escape(bonjour)}</p><p>{corps}</p><p>À très vite,<br>Alice</p>",
            text=f"{bonjour}\n\n{corps}\n\nÀ très vite,\nAlice\n",
        )
    except Exception as e:  # noqa: BLE001
        logger.warning("Liste d'attente : accusé de réception non envoyé à %s : %s", email, e)
    return {"ok": True}
