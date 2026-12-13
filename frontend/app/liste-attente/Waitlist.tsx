"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { AlicePresence } from "../onboarding/components/AlicePresence";
import { API_BASE_URL } from "@/lib/config";
import { OBJECTIFS } from "@/lib/waitlist";

type State = "idle" | "sending" | "done" | "error";

export function Waitlist() {
  const [email, setEmail] = useState("");
  const [prenom, setPrenom] = useState("");
  const [objectif, setObjectif] = useState<string>(OBJECTIFS[0]);
  const [site, setSite] = useState("");
  const [state, setState] = useState<State>("idle");
  const [message, setMessage] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setState("sending");
    setMessage("");
    try {
      const res = await fetch(`${API_BASE_URL}/api/liste-attente`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, prenom, objectif, site }),
      });
      if (res.ok) {
        setState("done");
        return;
      }
      const data = await res.json().catch(() => null);
      setMessage(data?.detail || "Inscription impossible pour le moment. Réessaie plus tard.");
      setState("error");
    } catch {
      setMessage("Inscription impossible pour le moment. Réessaie plus tard.");
      setState("error");
    }
  }

  return (
    <main className="min-h-[100dvh] bg-[#FAFAF8] flex flex-col items-center justify-center gap-8 px-6 py-12">
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.45, ease: [0.16, 1, 0.3, 1] }}
        className="w-full max-w-md flex flex-col items-center gap-7 text-center"
      >
        <AlicePresence emotion={state === "done" ? "happy" : "listening"} />

        {state === "done" ? (
          <div className="flex flex-col gap-3">
            <h1 className="text-2xl font-medium tracking-tight text-[#1A1A18]">C&apos;est noté.</h1>
            <p className="text-[#6B6B68] leading-relaxed">
              Tu es sur la liste. Je t&apos;écris dès qu&apos;une place se libère : garde un œil sur ta
              boîte mail (et tes spams, au cas où).
            </p>
          </div>
        ) : (
          <>
            <div className="flex flex-col gap-3">
              <h1 className="text-2xl font-medium tracking-tight text-[#1A1A18]">
                Alice ouvre ses places par vagues.
              </h1>
              <p className="text-[#6B6B68] leading-relaxed">
                Pour que chaque candidat ait une Alice qui travaille vraiment pour lui, j&apos;ouvre
                l&apos;accès progressivement. Laisse ton e-mail : tu seras prévenu dès qu&apos;une
                place se libère.
              </p>
            </div>

            <form onSubmit={submit} className="w-full flex flex-col gap-3 text-left">
              <input
                type="email"
                required
                autoComplete="email"
                placeholder="ton@email.fr"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full rounded-xl border border-[#E5E5E0] bg-white px-4 py-3 text-[#1A1A18] outline-none focus:border-[#006045]"
              />
              <input
                type="text"
                autoComplete="given-name"
                placeholder="Prénom (facultatif)"
                value={prenom}
                onChange={(e) => setPrenom(e.target.value)}
                maxLength={60}
                className="w-full rounded-xl border border-[#E5E5E0] bg-white px-4 py-3 text-[#1A1A18] outline-none focus:border-[#006045]"
              />
              <select
                value={objectif}
                onChange={(e) => setObjectif(e.target.value)}
                aria-label="Ce que tu cherches"
                className="w-full rounded-xl border border-[#E5E5E0] bg-white px-4 py-3 text-[#1A1A18] outline-none focus:border-[#006045]"
              >
                {OBJECTIFS.map((o) => (
                  <option key={o} value={o}>
                    {o}
                  </option>
                ))}
              </select>
              {/* Invisible pour un humain : un robot le remplit. */}
              <input
                type="text"
                tabIndex={-1}
                autoComplete="off"
                aria-hidden="true"
                value={site}
                onChange={(e) => setSite(e.target.value)}
                className="absolute -left-[9999px] h-0 w-0 opacity-0"
              />
              <button
                type="submit"
                disabled={state === "sending"}
                className="w-full rounded-xl bg-[#006045] px-4 py-3 font-medium text-white transition hover:bg-[#004d37] disabled:opacity-60"
              >
                {state === "sending" ? "Inscription…" : "Rejoindre la liste d'attente"}
              </button>
              {state === "error" && <p className="text-sm text-[#B3261E]">{message}</p>}
            </form>
          </>
        )}
      </motion.div>
    </main>
  );
}
